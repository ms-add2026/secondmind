"""Test historical date filtering in retrieval."""
from __future__ import annotations

from datetime import datetime

import pytest

from backend.app.schemas.brain import BrainCreate
from backend.app.services.brain import create_brain
from backend.app.services.ingestion import ingest_document
from backend.app.services.retrieval import hybrid_retrieve


# Use naive datetimes because SQLite stores them without timezone info
PAST_DATE = datetime(2024, 6, 1)
FUTURE_DATE = datetime(2025, 1, 1)
CUTOFF = datetime(2024, 7, 1)


@pytest.mark.asyncio
async def test_before_date_excludes_future_chunks(db, embed_provider):
    """Chunks with effective_date after the cutoff must not appear."""
    brain = create_brain(db, BrainCreate(name="temporal-brain"))

    await ingest_document(
        db, brain.id, "old.txt", "txt",
        "Old decision: use PostgreSQL from 2024.",
        embed_provider,
        effective_date=PAST_DATE,
    )

    await ingest_document(
        db, brain.id, "new.txt", "txt",
        "New decision: use SQLite for the demo prototype.",
        embed_provider,
        effective_date=FUTURE_DATE,
    )

    # Query before cutoff: should only see old document
    results = await hybrid_retrieve(
        db, brain.id, "database decision", embed_provider, top_k=10, before_date=CUTOFF
    )

    dates = [r.effective_date for r in results if r.effective_date is not None]
    for d in dates:
        # Ensure all returned dates are before or equal to the cutoff
        assert d <= CUTOFF, f"Found chunk with effective_date={d} after cutoff={CUTOFF}"


@pytest.mark.asyncio
async def test_no_date_filter_returns_all(db, embed_provider):
    """Without a date filter, all chunks in the brain are returned."""
    brain = create_brain(db, BrainCreate(name="all-dates-brain"))

    await ingest_document(
        db, brain.id, "doc1.txt", "txt",
        "Past content about architecture.",
        embed_provider,
        effective_date=PAST_DATE,
    )
    await ingest_document(
        db, brain.id, "doc2.txt", "txt",
        "Future content about architecture.",
        embed_provider,
        effective_date=FUTURE_DATE,
    )

    results = await hybrid_retrieve(
        db, brain.id, "architecture", embed_provider, top_k=10, before_date=None
    )
    assert len(results) >= 2
