import os
from typing import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session


def get_database_url() -> str:
    return os.getenv("DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/task_tracker")


# Lazy engine initialization to allow DATABASE_URL to be set before first use
_engine = None
_session_local = None


def get_engine():
    global _engine
    if _engine is None:
        _engine = create_engine(get_database_url())
    return _engine


def get_session_local():
    global _session_local
    if _session_local is None:
        _session_local = sessionmaker(autocommit=False, autoflush=False, bind=get_engine())
    return _session_local


# Module-level aliases for backward compatibility (used by main.py)
@property
def engine(self):
    return get_engine()


# These are accessed as module attributes by main.py, so provide them as functions
# that are called in main.py's on_startup
engine = None  # Will be set on first access via get_engine()
SessionLocal = None  # Will be set on first access via get_session_local()


def init_engine():
    """Initialize engine and session factory. Called at startup."""
    global engine, SessionLocal
    engine = get_engine()
    SessionLocal = get_session_local()
    return engine


def get_db() -> Generator[Session, None, None]:
    session_factory = get_session_local()
    db = session_factory()
    try:
        yield db
    finally:
        db.close()
