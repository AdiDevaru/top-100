from datetime import datetime, timezone
from sqlalchemy import BigInteger, Boolean, DateTime, Index, Integer, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.session import Base


def utcnow() -> datetime:
    """Return the current timezone-aware UTC timestamp."""
    return datetime.now(timezone.utc)


class User(Base):
    """
    ORM model for `public.users`.

    Shared by guest players (`is_guest=True`) and registered/Google users
    (`is_guest=False`) to avoid duplicating foreign keys across modes.
    """

    __tablename__ = "users"
    __table_args__ = (
        Index("idx_users_secret_key", "secret_key"),
        Index("idx_users_username", "username"),
        {"extend_existing": True},
    )

    # BIGINT in PostgreSQL; falls back to INTEGER in SQLite for autoincrement tests
    id: Mapped[int] = mapped_column(
        BigInteger().with_variant(Integer, "sqlite"),
        primary_key=True,
        autoincrement=True,
    )
    username: Mapped[str] = mapped_column(Text, unique=True, nullable=False)
    secret_key: Mapped[str] = mapped_column(Text, unique=True, nullable=False)

    # Guest device metadata captured at creation
    ip_address: Mapped[str | None] = mapped_column(Text, nullable=True)
    web_fingerprint: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Nullable fields reserved for Milestone 3 (Email/Password & Google Sign-In)
    email: Mapped[str | None] = mapped_column(Text, unique=True, nullable=True)
    password_hash: Mapped[str | None] = mapped_column(Text, nullable=True)
    google_id: Mapped[str | None] = mapped_column(Text, unique=True, nullable=True)
    profile_image: Mapped[str | None] = mapped_column(Text, nullable=True)

    is_guest: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=utcnow,
    )

    # Relationships: one user owns many sessions and submitted round answers
    sessions = relationship("GameSession", back_populates="user", cascade="all, delete-orphan")
    answers = relationship("GameAnswer", back_populates="user", cascade="all, delete-orphan")