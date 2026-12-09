"""Game models"""
import uuid

from django.conf import settings
from django.db import models


class GameSession(models.Model):
    """One game: a category, 5 rounds, and 1 to 10 players."""

    # Fixed rules
    TOTAL_ROUNDS = 5
    SECONDS_PER_GUESS = 60
    MAX_PLAYERS = 10

    class Category(models.TextChoices):
        MOVIES = "movies"
        TV_SERIES = "tv_series"
        RICHEST_PEOPLE = "richest_people"
        YOUTUBERS = "youtubers"
        INSTAGRAM_ACCOUNTS = "instagram_accounts"
        COUNTRIES = "countries"
        FC27_PLAYERS = "fc27_players"
        SPOTIFY_TOP_SONGS = "spotify_top_songs"
        BILLBOARD_TOP_SONGS = "billboard_top_songs"

    class Mode(models.TextChoices):
        SINGLE = "singleplayer"
        MULTI = "multiplayer"

    class Status(models.TextChoices):
        WAITING = "waiting"  # multiplayer lobby, players can still join
        IN_PROGRESS = "in_progress"
        FINISHED = "finished"
        ABANDONED = "abandoned"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    host = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="hosted_sessions")
    category = models.CharField(max_length=30, choices=Category.choices)
    mode = models.CharField(max_length=20, choices=Mode.choices, default=Mode.SINGLE)
    status = models.CharField(max_length=15, choices=Status.choices, default=Status.WAITING)
    join_code = models.CharField(max_length=8, unique=True, null=True, blank=True)

    # Turn tracking
    current_round = models.PositiveSmallIntegerField(default=1)
    num_players = models.PositiveSmallIntegerField(default=1)
    
    created_at = models.DateTimeField(auto_now_add=True)
    started_at = models.DateTimeField(null=True, blank=True)
    finished_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "game_sessions"
        indexes = [
            models.Index(fields=["status"]),
            models.Index(fields=["mode"]),
            models.Index(fields=["category"]),
            models.Index(fields=["finished_at"]),
            models.Index(fields=["category", "mode"]),
            models.Index(fields=["category", "mode", "status"]),
        ]
    def __str__(self):
        return f"{self.category} | session: {self.id}"


class GamePlayer(models.Model):
    """A user inside a session, with their total points."""

    session = models.ForeignKey(GameSession, on_delete=models.CASCADE, related_name="players")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="game_players")
    
    is_host = models.BooleanField(default=False)
    total_points = models.PositiveIntegerField(default=0)
    joined_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "game_players"
        constraints = [
            models.UniqueConstraint(fields=["session", "user"], name="one_player_per_session"),
        ]
        indexes = [
            models.Index(fields=["session", "-total_points"]),
        ]

    def __str__(self):
        return f"{self.user_id} in {self.session_id}: {self.total_points}"


class GamePick(models.Model):
    """An item picked in a session. The unique constraint blocks duplicate guesses."""

    class Outcome(models.TextChoices):
        GUESSED = "guessed"
        INCORRECT = "incorrect_guess"
        GAVE_UP = "gave_up"      # 0 points
        TIMED_OUT = "timed_out"  # 0 points
    
    session = models.ForeignKey(GameSession, on_delete=models.CASCADE, related_name="picks")
    player = models.ForeignKey(GamePlayer, on_delete=models.CASCADE, related_name="picks")
    guess_text = models.CharField(max_length=255, blank=True)
    outcome = models.CharField(max_length=15, choices=Outcome.choices)
    round_number = models.PositiveSmallIntegerField(default=1)
    points = models.PositiveSmallIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "game_picks"

    def __str__(self):
        return f"Player: {self.player.username} {self.guess_text or self.outcome} in Round {self.round_number}:"