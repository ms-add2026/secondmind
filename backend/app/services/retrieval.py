"""Hybrid retrieval: semantic cosine-similarity + FTS5 keyword search, fused via RRF."""
from __future__ import annotations

import struct
from datetime import datetime
from typing import Dict, List, Optional, Tuple

import numpy as np
from sqlalchemy import text
from sqlalchemy.orm import Session

from backend.app.models.chunk import Chunk
from backend.app.providers.embedding import EmbeddingProvider
from backend.app.schemas.retrieval import ChunkResult

RRF_K = 60  # standard RRF constant


def _bytes_to_vec(blob: bytes) -> np.ndarray:
    n = len(blob) // 4
    return np.array(struct.unpack(f"{n}f", blob), dtype=np.float32)


def _cosine_similarity(a: np.ndarray, b: np.ndarray) -> float:
    if np.linalg.norm(a) == 0 or np.linalg.norm(b) == 0:
        return 0.0
    return float(np.dot(a, b))


# ---------------------------------------------------------------------------
# Semantic retrieval
# ---------------------------------------------------------------------------

def _semantic_search(
    db: Session,
    brain_id: str,
    query_vec: np.ndarray,
    before_date: Optional[datetime],
    top_k: int,
) -> List[Tuple[str, float]]:
    """Return [(chunk_id, cosine_score)] sorted descending."""
    q = db.query(Chunk).filter(Chunk.brain_id == brain_id, Chunk.embedding.isnot(None))
    if before_date is not None:
        # Store cutoff as naive UTC for SQLite compatibility
        cutoff_naive = before_date.replace(tzinfo=None) if before_date.tzinfo else before_date
        q = q.filter(
            (Chunk.effective_date == None) | (Chunk.effective_date <= cutoff_naive)  # noqa: E711
        )
    all_chunks = q.all()
    if not all_chunks:
        return []

    scored: List[Tuple[str, float]] = []
    for chunk in all_chunks:
        vec = _bytes_to_vec(chunk.embedding)
        score = _cosine_similarity(query_vec, vec)
        scored.append((chunk.id, score))

    scored.sort(key=lambda x: x[1], reverse=True)
    return scored[:top_k]


# ---------------------------------------------------------------------------
# FTS5 keyword retrieval
# ---------------------------------------------------------------------------

def _keyword_search(
    db: Session,
    brain_id: str,
    query: str,
    before_date: Optional[datetime],
    top_k: int,
) -> List[Tuple[str, float]]:
    """Return [(chunk_id, bm25_score)] sorted descending."""
    # FTS5 returns negative bm25 values; lower is better so we negate.
    sql = text(
        """
        SELECT cf.chunk_id, bm25(chunks_fts) AS score
        FROM chunks_fts cf
        JOIN chunks c ON c.id = cf.chunk_id
        WHERE chunks_fts MATCH :query
          AND cf.brain_id = :brain_id
          AND (:before_date IS NULL OR c.effective_date IS NULL OR c.effective_date <= :before_date)
        ORDER BY score ASC
        LIMIT :top_k
        """
    )
    rows = db.execute(
        sql,
        {
            "query": query,
            "brain_id": brain_id,
            "before_date": before_date.replace(tzinfo=None).isoformat() if before_date and before_date.tzinfo else (before_date.isoformat() if before_date else None),
            "top_k": top_k,
        },
    ).fetchall()
    # Negate bm25 so higher is better
    return [(row[0], -row[1]) for row in rows]


# ---------------------------------------------------------------------------
# Reciprocal Rank Fusion
# ---------------------------------------------------------------------------

def _rrf(
    ranked_lists: List[List[str]],
    k: int = RRF_K,
) -> List[Tuple[str, float]]:
    scores: Dict[str, float] = {}
    for ranked in ranked_lists:
        for rank, doc_id in enumerate(ranked, start=1):
            scores[doc_id] = scores.get(doc_id, 0.0) + 1.0 / (k + rank)
    return sorted(scores.items(), key=lambda x: x[1], reverse=True)


# ---------------------------------------------------------------------------
# Public interface
# ---------------------------------------------------------------------------

async def hybrid_retrieve(
    db: Session,
    brain_id: str,
    query: str,
    embedding_provider: EmbeddingProvider,
    top_k: int = 10,
    before_date: Optional[datetime] = None,
) -> List[ChunkResult]:
    query_vec = await embedding_provider.embed(query)

    sem_results = _semantic_search(db, brain_id, query_vec, before_date, top_k * 2)
    kw_results = _keyword_search(db, brain_id, query, before_date, top_k * 2)

    sem_ranked = [cid for cid, _ in sem_results]
    kw_ranked = [cid for cid, _ in kw_results]

    sem_rank_map = {cid: rank for rank, cid in enumerate(sem_ranked, start=1)}
    kw_rank_map = {cid: rank for rank, cid in enumerate(kw_ranked, start=1)}

    fused = _rrf([sem_ranked, kw_ranked])[:top_k]

    # Fetch chunks by id
    if not fused:
        return []

    chunk_ids = [cid for cid, _ in fused]
    score_map = dict(fused)

    chunks = db.query(Chunk).filter(Chunk.id.in_(chunk_ids)).all()
    chunk_map = {c.id: c for c in chunks}

    results: List[ChunkResult] = []
    for cid, rrf_score in fused:
        chunk = chunk_map.get(cid)
        if chunk is None:
            continue
        results.append(
            ChunkResult(
                chunk_id=cid,
                document_id=chunk.document_id,
                content=chunk.content,
                source_uri=chunk.source_uri,
                source_section=chunk.source_section,
                effective_date=chunk.effective_date,
                rrf_score=rrf_score,
                semantic_rank=sem_rank_map.get(cid),
                keyword_rank=kw_rank_map.get(cid),
            )
        )
    return results
