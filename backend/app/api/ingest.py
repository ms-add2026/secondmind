from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.app.core.database import get_db
from backend.app.providers.embedding import get_embedding_provider
from backend.app.schemas.ingest import IngestRequest, IngestResponse
from backend.app.services.ingestion import ingest_document
from backend.app.services.brain import get_brain

router = APIRouter(prefix="/brains/{brain_id}/ingest", tags=["ingestion"])


@router.post("", response_model=IngestResponse)
async def ingest(brain_id: str, payload: IngestRequest, db: Session = Depends(get_db)):
    if get_brain(db, brain_id) is None:
        raise HTTPException(status_code=404, detail="Brain not found")

    embedding_provider = get_embedding_provider()
    try:
        result = await ingest_document(
            db=db,
            brain_id=brain_id,
            source_uri=payload.source_uri,
            source_type=payload.source_type,
            content=payload.content,
            embedding_provider=embedding_provider,
            title=payload.title,
            effective_date=payload.effective_date,
        )
    finally:
        if hasattr(embedding_provider, "close"):
            await embedding_provider.close()

    message = "Duplicate document, skipped." if result.duplicate else "Document ingested."
    return IngestResponse(
        document_id=result.document_id,
        chunk_count=result.chunk_count,
        duplicate=result.duplicate,
        message=message,
    )
