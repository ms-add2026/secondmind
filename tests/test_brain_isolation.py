"""Test brain isolation: data must never leak between brains."""
from __future__ import annotations

import pytest

from backend.app.models.brain import Brain
from backend.app.models.document import Document
from backend.app.models.chunk import Chunk
from backend.app.services.brain import create_brain
from backend.app.services.ingestion import ingest_document
from backend.app.services.retrieval import hybrid_retrieve
from backend.app.schemas.brain import BrainCreate


@pytest.mark.asyncio
async def test_brain_isolation_query(db, embed_provider):
    """Retrieval must only return chunks from the specified brain."""
    # Create two brains
    brain_a = create_brain(db, BrainCreate(name="brain-a"))
    brain_b = create_brain(db, BrainCreate(name="brain-b"))

    # Ingest into brain_a
    await ingest_document(
        db,
        brain_a.id,
        "doc-a.txt",
        "txt",
        "Alpha data only visible to brain A.",
        embed_provider,
    )

    # Ingest into brain_b
    await ingest_document(
        db,
        brain_b.id,
        "doc-b.txt",
        "txt",
        "Beta data only visible to brain B.",
        embed_provider,
    )

    # Query brain A: should not see brain B data
    results_a = await hybrid_retrieve(db, brain_a.id, "Beta data", embed_provider, top_k=5)
    assert len(results_a) == 0 or all("Beta" not in r.content for r in results_a)

    results_a2 = await hybrid_retrieve(db, brain_a.id, "Alpha data", embed_provider, top_k=5)
    assert any("Alpha" in r.content for r in results_a2)

    # Query brain B: should not see brain A data
    results_b = await hybrid_retrieve(db, brain_b.id, "Alpha data", embed_provider, top_k=5)
    assert len(results_b) == 0 or all("Alpha" not in r.content for r in results_b)


def test_brain_isolation_document_count(db):
    """Each brain's document count is independent."""
    brain_a = create_brain(db, BrainCreate(name="brain-x"))
    brain_b = create_brain(db, BrainCreate(name="brain-y"))

    # Insert a doc into brain_a
    doc = Document(
        brain_id=brain_a.id,
        source_uri="test.txt",
        source_type="txt",
        content_hash="abc123",
        raw_content="Test content",
    )
    db.add(doc)
    db.commit()

    # Count for brain A and B
    count_a = db.query(Document).filter(Document.brain_id == brain_a.id).count()
    count_b = db.query(Document).filter(Document.brain_id == brain_b.id).count()

    assert count_a == 1
    assert count_b == 0
