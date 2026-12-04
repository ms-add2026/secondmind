from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.app.core.database import get_db
from backend.app.schemas.brain import BrainCreate, BrainResponse, BrainUpdate
from backend.app.services.brain import (
    create_brain,
    delete_brain,
    get_brain,
    list_brains,
    update_brain,
)

router = APIRouter(prefix="/brains", tags=["brains"])


@router.post("", response_model=BrainResponse, status_code=status.HTTP_201_CREATED)
def create(payload: BrainCreate, db: Session = Depends(get_db)):
    return create_brain(db, payload)


@router.get("", response_model=List[BrainResponse])
def list_all(db: Session = Depends(get_db)):
    return list_brains(db)


@router.get("/{brain_id}", response_model=BrainResponse)
def get_one(brain_id: str, db: Session = Depends(get_db)):
    brain = get_brain(db, brain_id)
    if brain is None:
        raise HTTPException(status_code=404, detail="Brain not found")
    return brain


@router.patch("/{brain_id}", response_model=BrainResponse)
def update(brain_id: str, payload: BrainUpdate, db: Session = Depends(get_db)):
    brain = update_brain(db, brain_id, payload)
    if brain is None:
        raise HTTPException(status_code=404, detail="Brain not found")
    return brain


@router.delete("/{brain_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete(brain_id: str, db: Session = Depends(get_db)):
    if not delete_brain(db, brain_id):
        raise HTTPException(status_code=404, detail="Brain not found")
