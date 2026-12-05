from datetime import datetime
from typing import Any, Literal
from uuid import UUID
from pydantic import BaseModel, ConfigDict, Field


class CategoryInfo(BaseModel):
    """Public metadata for one playable Top 100 category."""

    slug: str
    name: str
    group: str
    description: str
    ranking_metric: str
    total_available: int
    total_rounds: int = 5
    guess_duration_seconds: int = 60


class StartSinglePlayerRequest(BaseModel):
    """Request body to start a new 5-round Single-Player session."""

    category_slug: str
    # Optional browser fingerprint sent on first visit to create a guest secret_key
    web_fingerprint: str | None = Field(default=None, max_length=500)


class RoundResultOut(BaseModel):
    """Summary of one completed round (1..5), enriched from in-memory category cache."""

    round_number: int
    user_answer: str
    outcome: Literal["correct", "duplicate", "out_of_top_100", "incorrect", "skipped"]
    matched_rank: int | None = None
    entity_name: str | None = None
    points_received: int = 0
    image_url: str | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)


class SessionStateOut(BaseModel):
    """
    Current state of a game session returned on start, resume, or finish.

    Only already-played rounds are included — unguessed Top 100 answers are never exposed.
    """

    # Allows Pydantic to read values directly from SQLAlchemy model attributes
    model_config = ConfigDict(from_attributes=True)

    session_id: UUID
    # Issued once when creating a new guest token; client saves it for X-User-Token header
    user_token: str | None = None
    category: CategoryInfo
    status: Literal["active", "completed", "abandoned"]
    current_round: int
    total_rounds: int = 5
    guess_duration_seconds: int = 60
    points: int
    created_at: datetime
    rounds: list[RoundResultOut] = Field(default_factory=list)


class GuessSubmitRequest(BaseModel):
    """
    Request body when submitting a round guess.

    Sending "" (empty string) counts as skipping the current round for 0 points.
    """

    answer: str = Field(default="", max_length=200)


class GuessResponseOut(BaseModel):
    """Immediate validation and scoring result after one round guess or skip."""

    round_number: int
    outcome: Literal["correct", "duplicate", "out_of_top_100", "incorrect", "skipped"]
    message: str
    points_received: int
    matched_rank: int | None = None
    entity_name: str | None = None
    image_url: str | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)
    total_points: int
    current_round: int
    session_status: Literal["active", "completed", "abandoned"]


class ResultEntryOut(BaseModel):
    """One ranked Top 100 entry shown on the post-game results screen."""

    rank: int
    entity_name: str
    guessed: bool
    image_url: str | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)


class GameResultsOut(BaseModel):
    """
    Final results payload unlocked ONLY after a session is completed or abandoned.

    Includes total points, played round history, and the full Top 100 answer reveal.
    """

    session_id: UUID
    category: CategoryInfo
    status: Literal["completed", "abandoned"]
    points: int
    rounds_played: list[RoundResultOut]
    entries: list[ResultEntryOut]