"""Test ingestion parsers and chunking."""
from __future__ import annotations

import pytest

from backend.app.schemas.brain import BrainCreate
from backend.app.services.brain import create_brain
from backend.app.services.ingestion import ingest_document, _parse_markdown, _split_into_chunks


@pytest.mark.asyncio
async def test_markdown_ingestion(db, embed_provider):
    brain = create_brain(db, BrainCreate(name="md-brain"))
    md_content = """# Introduction
This is an intro section.

## Background
Some background info here.
"""
    result = await ingest_document(
        db, brain.id, "doc.md", "markdown", md_content, embed_provider
    )
    assert result.duplicate is False
    assert result.chunk_count >= 1


@pytest.mark.asyncio
async def test_json_ingestion(db, embed_provider):
    brain = create_brain(db, BrainCreate(name="json-brain"))
    json_content = '{"name": "Alice", "role": "Engineer", "bio": "Alice works on backend services and loves databases."}'

    result = await ingest_document(
        db, brain.id, "doc.json", "json", json_content, embed_provider
    )
    assert result.duplicate is False
    assert result.chunk_count >= 1


def test_parse_markdown():
    md = """# Title
Section one content.

## Subtitle
Section two content here.
"""
    sections = _parse_markdown(md)
    assert len(sections) == 2
    assert sections[0][1] == "Title"
    assert sections[1][1] == "Subtitle"


def test_split_into_chunks():
    text = "a" * 1000
    chunks = _split_into_chunks(text, size=400, overlap=80)
    assert len(chunks) > 1
    # Each chunk except last should be 400 chars
    assert len(chunks[0]) == 400
