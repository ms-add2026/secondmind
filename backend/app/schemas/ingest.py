from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class IngestRequest(BaseModel):
    source_uri: str = Field(..., description="File path or URL identifying the source.")
    source_type: str = Field(..., description="markdown | txt | json")
    content: str = Field(..., description="Raw text/JSON content of the document.")
    title: Optional[str] = None
    effective_date: Optional[datetime] = None


class IngestResponse(BaseModel):
    document_id: str
    chunk_count: int
    duplicate: bool
    message: str
