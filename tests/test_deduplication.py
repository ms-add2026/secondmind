"""Test duplicate ingestion handling."""
from __future__ import annotations

import pytest

from backend.app.schemas.brain import BrainCreate
from backend.app.services.brain import create_brain
from backend.app.services.ingestion import ingest_document
from backend.app.models.document import Document


@pytest.mark.asyncio
async def test_duplicate_document_rejected(db, embed_provider):
    """Duplicate content (same hash) should be rejected."""
    brain = create_brain(db, BrainCreate(name="test-brain"))
    content = "This is the original content."

    # First ingest
    result1 = await ingest_document(
        db, brain.id, "doc1.txt", "txt", content, embed_provider
    )
    assert result1.duplicate is False
    assert result1.chunk_count > 0

    # Second ingest with same content
    result2 = await ingest_document(
        db, brain.id, "doc2.txt", "txt", content, embed_provider
    )
    assert result2.duplicate is True
    assert result2.chunk_count == 0

    # Verify only one document in the DB
    doc_count = db.query(Document).filter(Document.brain_id == brain.id).count()
    assert doc_count == 1


@pytest.mark.asyncio
async def test_different_content_allowed(db, embed_provider):
    """Different content in the same brain should be allowed."""
    brain = create_brain(db, BrainCreate(name="test-brain"))
    content_a = "First document content."
    content_b = "Second document content."

    result_a = await ingest_document(
        db, brain.id, "doc-a.txt", "txt", content_a, embed_provider
    )
    result_b = await ingest_document(
        db, brain.id, "doc-b.txt", "txt", content_b, embed_provider
    )

    assert result_a.duplicate is False
    assert result_b.duplicate is False

    doc_count = db.query(Document).filter(Document.brain_id == brain.id).count()
    assert doc_count == 2
