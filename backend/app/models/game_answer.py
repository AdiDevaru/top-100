import uuid
from sqlalchemy import BigInteger, CheckConstraint, ForeignKey, Index, Integer, Text, Uuid, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.session import Base


class GameAnswer(Base):
    """
    ORM model for `public.game_answers`.

    Stores one round's submitted guess (or "" if skipped), matched rank,
    and points awarded.
    """

    __tablename__ = "game_answers"
    __table_args__ = (
        CheckConstraint("round_number BETWEEN 1 AND 5", name="ck_game_answers_round_range"),
        # Enforce 1 guess per user per round in a session
        Index("uq_game_answers_session_user_round", "session_id", "user_id", "round_number", unique=True),
        # Prevent the same Top 100 rank from awarding points twice in the same session
        Index(
            "uq_game_answers_session_correct_rank",
            "session_id",
            "matched_rank",
            unique=True,
            postgresql_where=text("points_received > 0"),
            sqlite_where=text("points_received > 0"),
        ),
        {"extend_existing": True},
    )

    id: Mapped[int] = mapped_column(
        BigInteger().with_variant(Integer, "sqlite"),
        primary_key=True,
        autoincrement=True,
    )
    session_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("game_sessions.id", ondelete="CASCADE"),
        nullable=False,
    )
    user_id: Mapped[int] = mapped_column(
        BigInteger().with_variant(Integer, "sqlite"),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
    )
    round_number: Mapped[int] = mapped_column(Integer, nullable=False)
    user_answer: Mapped[str] = mapped_column(Text, nullable=False, default="")
    matched_rank: Mapped[int | None] = mapped_column(Integer, nullable=True)
    points_received: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    # Relationships back to parent session and submitting user
    session = relationship("GameSession", back_populates="answers")
    user = relationship("User", back_populates="answers")