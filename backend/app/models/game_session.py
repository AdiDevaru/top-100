import uuid
from datetime import datetime, timezone
from sqlalchemy import BigInteger, CheckConstraint, DateTime, ForeignKey, Integer, String, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.session import Base


def utcnow() -> datetime:
    """Return the current timezone-aware UTC timestamp."""
    return datetime.now(timezone.utc)


class GameSession(Base):
    """
    ORM model for `public.game_sessions`.

    Created once when a game starts; tracks current round (1..5) and total points.
    """

    __tablename__ = "game_sessions"
    __table_args__ = (
        CheckConstraint("mode IN ('singleplayer', 'multiplayer')", name="ck_game_sessions_mode"),
        {"extend_existing": True},
    )

    # Python generates UUID4 so both PostgreSQL and SQLite get valid UUIDs
    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    user_id: Mapped[int] = mapped_column(
        BigInteger().with_variant(Integer, "sqlite"),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
    )
    category_slug: Mapped[str] = mapped_column(String(80), nullable=False)
    mode: Mapped[str] = mapped_column(String(20), nullable=False, default="singleplayer")
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="active")
    current_round: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    points: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=utcnow,
    )

    # Relationships back to owner User and child GameAnswer rows
    user = relationship("User", back_populates="sessions")
    answers = relationship(
        "GameAnswer",
        back_populates="session",
        cascade="all, delete-orphan",
        order_by="GameAnswer.round_number",
    )