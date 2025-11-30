from contextlib import contextmanager
from typing import Iterator, Optional

from sqlalchemy import create_engine
from sqlalchemy.pool import StaticPool
from sqlalchemy.orm import declarative_base, sessionmaker

from .config import DEFAULT_ENGINE_URL

Base = declarative_base()


def get_engine(url: Optional[str] = None):
    """Create a SQLAlchemy engine with sane defaults."""
    engine_url = url or DEFAULT_ENGINE_URL
    connect_args = {}
    engine_kwargs = {"future": True}
    if engine_url.startswith("sqlite"):
        connect_args = {"check_same_thread": False}
        engine_kwargs["connect_args"] = connect_args
        if engine_url.endswith(":memory:") or engine_url.endswith("=memory:"):
            engine_kwargs["poolclass"] = StaticPool
    return create_engine(engine_url, **engine_kwargs)


# Global engine/session factory for the CLI and GUI.
ENGINE = get_engine()
SessionLocal = sessionmaker(bind=ENGINE, autoflush=False, autocommit=False, future=True)


def init_db(engine=None) -> None:
    """Create database tables if they do not exist."""
    target_engine = engine or ENGINE
    Base.metadata.create_all(target_engine)


@contextmanager
def session_scope(session_factory=SessionLocal) -> Iterator:
    """Provide a transactional scope around a series of operations."""
    session = session_factory()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()
