from __future__ import annotations

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field


class RetrievalRequest(BaseModel):
    query: str = Field(..., min_length=1)
    top_k: int = Field(default=10, ge=1, le=100)
    before_date: Optional[datetime] = Field(
        default=None, description="Only return chunks with effective_date <= this value."
    )


class ChunkResult(BaseModel):
    model_config = {"from_attributes": True}

    chunk_id: str
    document_id: str
    content: str
    source_uri: str
    source_section: Optional[str]
    effective_date: Optional[datetime]
    rrf_score: float
    semantic_rank: Optional[int]
    keyword_rank: Optional[int]


class RetrievalResponse(BaseModel):
    results: List[ChunkResult]
    query: str
    brain_id: str
