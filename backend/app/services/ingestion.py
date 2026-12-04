"""Ingestion service: parse → chunk → embed → persist."""
from __future__ import annotations

import hashlib
import json
import re
import struct
from datetime import datetime
from typing import Callable, Dict, List, NamedTuple, Optional, Tuple

from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.app.models.document import Document
from backend.app.models.chunk import Chunk
from backend.app.providers.embedding import EmbeddingProvider


CHUNK_SIZE = 400  # characters
CHUNK_OVERLAP = 80  # characters


class IngestResult(NamedTuple):
    document_id: str
    chunk_count: int
    duplicate: bool


# ---------------------------------------------------------------------------
# Parsers
# ---------------------------------------------------------------------------

def _parse_markdown(content: str) -> List[Tuple[str, Optional[str]]]:
    """Return [(section_text, section_heading)]."""
    sections: List[Tuple[str, Optional[str]]] = []
    current_heading: Optional[str] = None
    current_lines: list[str] = []

    for line in content.splitlines():
        heading_match = re.match(r"^(#{1,6})\s+(.*)", line)
        if heading_match:
            if current_lines:
                sections.append((" ".join(current_lines).strip(), current_heading))
                current_lines = []
            current_heading = heading_match.group(2).strip()
        else:
            stripped = line.strip()
            if stripped:
                current_lines.append(stripped)

    if current_lines:
        sections.append((" ".join(current_lines).strip(), current_heading))

    return sections or [(content.strip(), None)]


def _parse_txt(content: str) -> List[Tuple[str, Optional[str]]]:
    paragraphs = [p.strip() for p in re.split(r"\n{2,}", content) if p.strip()]
    return [(p, None) for p in paragraphs] or [(content.strip(), None)]


def _parse_json(content: str) -> List[Tuple[str, Optional[str]]]:
    """Flatten JSON into text segments."""
    try:
        data = json.loads(content)
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid JSON content: {exc}") from exc

    def _flatten(obj: object, path: str = "") -> List[Tuple[str, str]]:
        results = []
        if isinstance(obj, dict):
            for k, v in obj.items():
                results.extend(_flatten(v, f"{path}.{k}" if path else k))
        elif isinstance(obj, list):
            for i, v in enumerate(obj):
                results.extend(_flatten(v, f"{path}[{i}]"))
        else:
            text = str(obj).strip()
            if len(text) > 20:
                results.append((text, path or None))
        return results

    segments = _flatten(data)
    return segments or [(content, None)]


PARSERS: Dict[str, Callable[[str], List[Tuple[str, Optional[str]]]]] = {
    "markdown": _parse_markdown,
    "md": _parse_markdown,
    "txt": _parse_txt,
    "text": _parse_txt,
    "json": _parse_json,
}


def _split_into_chunks(text: str, size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> List[str]:
    """Sliding window character splitter."""
    if len(text) <= size:
        return [text]
    chunks = []
    start = 0
    while start < len(text):
        end = min(start + size, len(text))
        chunks.append(text[start:end])
        start += size - overlap
    return chunks


def _sha256(content: str) -> str:
    return hashlib.sha256(content.encode("utf-8")).hexdigest()


def _vec_to_bytes(vec) -> bytes:
    return struct.pack(f"{len(vec)}f", *vec)


# ---------------------------------------------------------------------------
# Main service function
# ---------------------------------------------------------------------------

async def ingest_document(
    db: Session,
    brain_id: str,
    source_uri: str,
    source_type: str,
    content: str,
    embedding_provider: EmbeddingProvider,
    title: Optional[str] = None,
    effective_date: Optional[datetime] = None,
) -> IngestResult:
    content_hash = _sha256(content)

    # Deduplication check
    existing = (
        db.query(Document)
        .filter(Document.brain_id == brain_id, Document.content_hash == content_hash)
        .first()
    )
    if existing:
        return IngestResult(document_id=existing.id, chunk_count=0, duplicate=True)

    # Parse content into segments
    normalised_type = source_type.lower().lstrip(".")
    parser = PARSERS.get(normalised_type)
    if parser is None:
        raise ValueError(f"Unsupported source_type: {source_type!r}")

    segments = parser(content)

    # Create document record
    doc = Document(
        brain_id=brain_id,
        source_uri=source_uri,
        source_type=normalised_type,
        content_hash=content_hash,
        title=title,
        effective_date=effective_date,
        raw_content=content,
    )
    db.add(doc)
    db.flush()  # get doc.id without committing

    chunk_index = 0
    chunks_created: List[Chunk] = []

    for segment_text, section_heading in segments:
        for chunk_text in _split_into_chunks(segment_text):
            if not chunk_text.strip():
                continue
            embedding_vec = await embedding_provider.embed(chunk_text)
            embedding_bytes = _vec_to_bytes(embedding_vec)

            chunk = Chunk(
                brain_id=brain_id,
                document_id=doc.id,
                chunk_index=chunk_index,
                content=chunk_text,
                source_uri=source_uri,
                source_section=section_heading,
                effective_date=effective_date,
                embedding=embedding_bytes,
            )
            db.add(chunk)
            db.flush()
            chunks_created.append(chunk)
            chunk_index += 1

    # Index into FTS5
    for chunk in chunks_created:
        db.execute(
            text(
                "INSERT INTO chunks_fts (chunk_id, brain_id, content) VALUES (:cid, :bid, :content)"
            ),
            {"cid": chunk.id, "bid": brain_id, "content": chunk.content},
        )

    db.commit()
    return IngestResult(document_id=doc.id, chunk_count=chunk_index, duplicate=False)
