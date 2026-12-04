"""Test retrieval and RRF fusion."""
from __future__ import annotations

import pytest

from backend.app.schemas.brain import BrainCreate
from backend.app.services.brain import create_brain
from backend.app.services.ingestion import ingest_document
from backend.app.services.retrieval import hybrid_retrieve, _rrf


@pytest.mark.asyncio
async def test_hybrid_retrieval_returns_results(db, embed_provider):
    brain = create_brain(db, BrainCreate(name="test-retrieval"))
    await ingest_document(
        db, brain.id, "data.txt", "txt",
        "FastAPI is a modern web framework. It supports async endpoints. It is fast and easy to use.",
        embed_provider,
    )

    results = await hybrid_retrieve(db, brain.id, "web framework", embed_provider, top_k=5)
    assert len(results) > 0
    assert any("FastAPI" in r.content for r in results)


def test_rrf_fusion():
    list_a = ["doc1", "doc2", "doc3"]
    list_b = ["doc3", "doc1", "doc4"]
    fused = _rrf([list_a, list_b], k=60)
    assert len(fused) == 4  # doc1, doc2, doc3, doc4
    # doc1 and doc3 should score higher (appear in both lists)
    ids = [doc_id for doc_id, _ in fused]
    assert "doc1" in ids
    assert "doc3" in ids
