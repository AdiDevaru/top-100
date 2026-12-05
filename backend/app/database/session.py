from collections.abc import Generator
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.core.config import get_settings

settings = get_settings()


class Base(DeclarativeBase):
    """
    Base class that all SQLAlchemy ORM model classes inherit from.

    SQLAlchemy uses `Base.metadata` to map Python classes to SQL tables.
    """
    pass


def _build_engine():
    """
    Create the SQLAlchemy Engine from DATABASE_URL.

    Automatically adjusts settings for SQLite (local tests) vs.
    Supabase PostgreSQL (Session Pooler with SSL and connection pooling).
    """
    db_url = settings.DATABASE_URL

    if db_url.startswith("sqlite"):
        # SQLite requires check_same_thread=False when shared across FastAPI threads
        return create_engine(
            db_url,
            connect_args={"check_same_thread": False},
        )

    # Require SSL when connecting to Supabase if not already specified in the URI
    connect_args = {}
    if "supabase" in db_url and "sslmode=" not in db_url:
        connect_args["sslmode"] = "require"

    # pool_pre_ping tests stale connections before using them (prevents dropped-idle errors)
    return create_engine(
        db_url,
        pool_pre_ping=True,
        pool_size=5,
        max_overflow=10,
        connect_args=connect_args,
    )


# Single shared Engine instance for the entire FastAPI application
engine = _build_engine()

# Factory that produces a fresh SQLAlchemy Session object per HTTP request
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)


def get_db() -> Generator[Session, None, None]:
    """
    FastAPI dependency that provides one database Session per request.

    Guarantees `db.close()` always runs in `finally`, even if an endpoint raises an error,
    so connections are returned to the pool instead of leaking.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()