"""TOP 100 category models"""

from django.db import models
from django.contrib.postgres.fields import ArrayField


class Movies(models.Model):
    id = models.BigAutoField(primary_key=True)
    imdb_rank = models.IntegerField(unique=True)
    tconst = models.TextField(unique=True)
    title_type = models.TextField()
    title = models.TextField()
    original_title = models.TextField(blank=True, null=True)
    release_year = models.IntegerField(blank=True, null=True)
    runtime_minutes = models.IntegerField(blank=True, null=True)
    director = models.TextField(blank=True, null=True)
    genre = ArrayField(models.TextField(), default=list)
    imdb_rating = models.DecimalField(max_digits=3, decimal_places=1, blank=True, null=True)
    num_votes = models.IntegerField(blank=True, null=True)
    weighted_score = models.DecimalField(max_digits=8, decimal_places=4, blank=True, null=True)
    original_language = models.TextField(blank=True, null=True)
    country_of_origin = models.TextField(blank=True, null=True)
    poster_url = models.TextField(blank=True, null=True)
    source_url = models.TextField()
    dataset_source = models.TextField()
    collected_at = models.DateTimeField()
    created_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'movies'


class TvSeries(models.Model):
    id = models.BigAutoField(primary_key=True)
    imdb_rank = models.IntegerField(unique=True)
    tconst = models.TextField(unique=True)
    title_type = models.TextField()
    title = models.TextField()
    original_title = models.TextField(blank=True, null=True)
    release_year = models.IntegerField(blank=True, null=True)
    end_year = models.IntegerField(blank=True, null=True)
    runtime_minutes = models.IntegerField(blank=True, null=True)
    director = models.TextField(blank=True, null=True)
    genre = ArrayField(models.TextField(), default=list)
    imdb_rating = models.DecimalField(max_digits=3, decimal_places=1, blank=True, null=True)
    num_votes = models.IntegerField(blank=True, null=True)
    weighted_score = models.DecimalField(max_digits=8, decimal_places=4, blank=True, null=True)
    original_language = models.TextField(blank=True, null=True)
    country_of_origin = models.TextField(blank=True, null=True)
    poster_url = models.TextField(blank=True, null=True)
    source_url = models.TextField()
    dataset_source = models.TextField()
    collected_at = models.DateTimeField()
    created_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'tv_series'


class RichestPeople(models.Model):
    id = models.BigAutoField(primary_key=True)
    rank = models.IntegerField(unique=True)
    forbes_rank = models.IntegerField()
    uri = models.TextField(unique=True)
    full_name = models.TextField()
    net_worth_display = models.TextField(blank=True, null=True)
    net_worth_billions = models.DecimalField(max_digits=10, decimal_places=3, blank=True, null=True)
    net_worth_millions = models.DecimalField(max_digits=12, decimal_places=3, blank=True, null=True)
    net_worth_usd = models.BigIntegerField()
    currency = models.TextField()
    age = models.IntegerField(blank=True, null=True)
    country = models.TextField(blank=True, null=True)
    primary_source_of_wealth = models.TextField(blank=True, null=True)
    company_or_business = models.TextField(blank=True, null=True)
    industry = models.TextField(blank=True, null=True)
    gender = models.TextField(blank=True, null=True)
    image_url = models.TextField(blank=True, null=True)
    source_url = models.TextField()
    source_name = models.TextField()
    dataset_source = models.TextField()
    last_updated = models.DateTimeField(blank=True, null=True)
    collected_at = models.DateTimeField()
    created_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'richest_people'


class Youtubers(models.Model):
    id = models.BigAutoField(primary_key=True)
    rank = models.IntegerField(unique=True)
    wiki_rank = models.IntegerField(blank=True, null=True)
    channel_name = models.TextField()
    youtube_channel_id = models.TextField(unique=True, blank=True, null=True)
    youtube_handle = models.TextField(blank=True, null=True)
    channel_url = models.TextField(unique=True)
    subscribers = models.BigIntegerField()
    subscribers_display = models.TextField(blank=True, null=True)
    total_views = models.BigIntegerField(blank=True, null=True)
    total_views_display = models.TextField(blank=True, null=True)
    primary_language = models.TextField(blank=True, null=True)
    content_category = models.TextField(blank=True, null=True)
    joined_youtube = models.TextField(blank=True, null=True)
    country = models.TextField(blank=True, null=True)
    creator_person_name = models.TextField(blank=True, null=True)
    channel_type = models.TextField(blank=True, null=True)
    profile_image_url = models.TextField(blank=True, null=True)
    source_url = models.TextField()
    dataset_source = models.TextField()
    last_updated = models.DateTimeField(blank=True, null=True)
    collected_at = models.DateTimeField()
    created_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'youtubers'


class InstagramAccounts(models.Model):
    id = models.BigAutoField(primary_key=True)
    rank = models.IntegerField(unique=True)
    wiki_rank = models.IntegerField(blank=True, null=True)
    username = models.TextField(unique=True)
    display_name = models.TextField()
    follower_count = models.BigIntegerField()
    followers_display = models.TextField(blank=True, null=True)
    is_brand_account = models.BooleanField()
    country = models.TextField(blank=True, null=True)
    content_category = models.TextField(blank=True, null=True)
    instagram_url = models.TextField(unique=True)
    profile_image_url = models.TextField(blank=True, null=True)
    source_url = models.TextField()
    dataset_source = models.TextField()
    last_updated = models.DateTimeField(blank=True, null=True)
    collected_at = models.DateTimeField()
    created_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'instagram_accounts'


class Countries(models.Model):
    id = models.BigAutoField(primary_key=True)
    area_rank = models.IntegerField(unique=True)
    population_rank = models.IntegerField(unique=True)
    country_name = models.TextField(unique=True)
    iso_alpha2 = models.TextField(unique=True, blank=True, null=True)
    iso_alpha3 = models.TextField(unique=True, blank=True, null=True)
    is_sovereign = models.BooleanField()
    un_member = models.BooleanField()
    total_area_km2 = models.DecimalField(max_digits=14, decimal_places=2)
    land_area_km2 = models.DecimalField(max_digits=14, decimal_places=2, blank=True, null=True)
    water_area_km2 = models.DecimalField(max_digits=14, decimal_places=2, blank=True, null=True)
    pct_water = models.DecimalField(max_digits=6, decimal_places=2, blank=True, null=True)
    population = models.BigIntegerField()
    pct_of_world_population = models.DecimalField(max_digits=6, decimal_places=2, blank=True, null=True)
    population_date = models.TextField(blank=True, null=True)
    capital = models.TextField(blank=True, null=True)
    region = models.TextField(blank=True, null=True)
    subregion = models.TextField(blank=True, null=True)
    flag_url = models.TextField(blank=True, null=True)
    source_url_area = models.TextField()
    source_url_population = models.TextField()
    collected_at = models.DateTimeField()
    created_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'countries'


class Fc27Players(models.Model):
    id = models.BigAutoField(primary_key=True)
    combined_rank = models.IntegerField(unique=True, blank=True, null=True)
    mens_rank = models.IntegerField(unique=True, blank=True, null=True)
    womens_rank = models.IntegerField(unique=True, blank=True, null=True)
    player_id = models.BigIntegerField(unique=True)
    player_name = models.TextField()
    first_name = models.TextField(blank=True, null=True)
    last_name = models.TextField(blank=True, null=True)
    overall_rating = models.IntegerField()
    position = models.TextField(blank=True, null=True)
    alternate_positions = models.TextField(blank=True, null=True)
    club = models.TextField(blank=True, null=True)
    league = models.TextField(blank=True, null=True)
    nationality = models.TextField(blank=True, null=True)
    gender = models.TextField()
    age = models.IntegerField(blank=True, null=True)
    birthdate = models.DateField(blank=True, null=True)
    preferred_foot = models.TextField(blank=True, null=True)
    skill_moves = models.IntegerField(blank=True, null=True)
    weak_foot = models.IntegerField(blank=True, null=True)
    height_cm = models.IntegerField(blank=True, null=True)
    weight_kg = models.IntegerField(blank=True, null=True)
    pace = models.IntegerField(blank=True, null=True)
    shooting = models.IntegerField(blank=True, null=True)
    passing = models.IntegerField(blank=True, null=True)
    dribbling = models.IntegerField(blank=True, null=True)
    defending = models.IntegerField(blank=True, null=True)
    physicality = models.IntegerField(blank=True, null=True)
    total_face_stats = models.IntegerField(blank=True, null=True)
    playstyles = models.TextField(blank=True, null=True)
    card_image_url = models.TextField(blank=True, null=True)
    source_url = models.TextField()
    dataset_source = models.TextField()
    collected_at = models.DateTimeField()
    created_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'fc27_players'


class SpotifyTopSongs(models.Model):
    id = models.BigAutoField(primary_key=True)
    rank = models.IntegerField(unique=True)
    song_title = models.TextField()
    artist = models.TextField()
    total_streams = models.BigIntegerField()
    streams_billions = models.DecimalField(max_digits=8, decimal_places=3, blank=True, null=True)
    daily_streams = models.BigIntegerField(blank=True, null=True)
    spotify_track_id = models.TextField(unique=True, blank=True, null=True)
    spotify_url = models.TextField(blank=True, null=True)
    album_title = models.TextField(blank=True, null=True)
    album_cover_url = models.TextField(blank=True, null=True)
    duration_sec = models.IntegerField(blank=True, null=True)
    explicit_lyrics = models.BooleanField(blank=True, null=True)
    preview_url = models.TextField(blank=True, null=True)
    deezer_url = models.TextField(blank=True, null=True)
    source_url = models.TextField()
    dataset_source = models.TextField()
    last_updated = models.DateTimeField(blank=True, null=True)
    collected_at = models.DateTimeField()
    created_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'spotify_top_songs'
        unique_together = (('song_title', 'artist'),)


class BillboardTopSongs(models.Model):
    id = models.BigAutoField(primary_key=True)
    rank = models.IntegerField(unique=True)
    song_title = models.TextField()
    artist = models.TextField()
    chart_points = models.IntegerField()
    peak_position = models.IntegerField()
    weeks_at_no_1 = models.IntegerField()
    weeks_in_top_10 = models.IntegerField()
    total_weeks_on_chart = models.IntegerField()
    first_chart_date = models.DateField(blank=True, null=True)
    last_chart_date = models.DateField(blank=True, null=True)
    release_year = models.IntegerField(blank=True, null=True)
    album_title = models.TextField(blank=True, null=True)
    album_cover_url = models.TextField(blank=True, null=True)
    duration_sec = models.IntegerField(blank=True, null=True)
    explicit_lyrics = models.BooleanField(blank=True, null=True)
    preview_url = models.TextField(blank=True, null=True)
    deezer_url = models.TextField(blank=True, null=True)
    source_url = models.TextField()
    dataset_source = models.TextField()
    last_updated = models.DateTimeField(blank=True, null=True)
    collected_at = models.DateTimeField()
    created_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'billboard_top_songs'
        unique_together = (('song_title', 'artist'),)
