"""Shared pytest fixtures.

All tests use in-memory SQLite with StaticPool so create_all and sessions
share the exact same connection.
"""
from __future__ import annotations

import asyncio
import os

os.environ.setdefault("DATABASE_URL", "sqlite:///:memory:")
os.environ.setdefault("OLLAMA_BASE_URL", "http://localhost:11434")

import pytest
from sqlalchemy import create_engine, text
from sqlalchemy.pool import StaticPool
from sqlalchemy.orm import sessionmaker, Session

from backend.app.providers.embedding import NumpyFallbackProvider


def _build_isolated_engine():
    """Build an in-memory SQLite engine where all connections share one pool."""
    from backend.app.core.database import Base
    import backend.app.models  # noqa: F401 – registers ORM models

    _engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    with _engine.begin() as conn:
        conn.execute(text("PRAGMA foreign_keys=ON"))

    Base.metadata.create_all(bind=_engine)

    with _engine.begin() as conn:
        conn.execute(
            text(
                """
                CREATE VIRTUAL TABLE IF NOT EXISTS chunks_fts
                USING fts5(
                    chunk_id UNINDEXED,
                    brain_id UNINDEXED,
                    content,
                    tokenize='porter unicode61'
                )
                """
            )
        )
    return _engine


@pytest.fixture(scope="function")
def engine():
    _engine = _build_isolated_engine()
    yield _engine
    _engine.dispose()


@pytest.fixture(scope="function")
def db(engine) -> Session:
    _Session = sessionmaker(bind=engine)
    session = _Session()
    yield session
    session.close()


@pytest.fixture
def embed_provider():
    return NumpyFallbackProvider(dim=16)


# Session-scoped engine for HTTP client tests to avoid rebuilding per-test
@pytest.fixture(scope="session")
def api_engine():
    _engine = _build_isolated_engine()
    yield _engine
    _engine.dispose()
