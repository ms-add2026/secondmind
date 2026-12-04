from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.app.core.database import get_db
from backend.app.providers.embedding import get_embedding_provider
from backend.app.schemas.retrieval import RetrievalRequest, RetrievalResponse
from backend.app.services.brain import get_brain
from backend.app.services.retrieval import hybrid_retrieve

router = APIRouter(prefix="/brains/{brain_id}/retrieve", tags=["retrieval"])


@router.post("", response_model=RetrievalResponse)
async def retrieve(brain_id: str, payload: RetrievalRequest, db: Session = Depends(get_db)):
    if get_brain(db, brain_id) is None:
        raise HTTPException(status_code=404, detail="Brain not found")

    embedding_provider = get_embedding_provider()
    try:
        results = await hybrid_retrieve(
            db=db,
            brain_id=brain_id,
            query=payload.query,
            embedding_provider=embedding_provider,
            top_k=payload.top_k,
            before_date=payload.before_date,
        )
    finally:
        if hasattr(embedding_provider, "close"):
            await embedding_provider.close()

    return RetrievalResponse(results=results, query=payload.query, brain_id=brain_id)
