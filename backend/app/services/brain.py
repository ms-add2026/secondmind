from __future__ import annotations

from datetime import datetime, timezone
from typing import List, Optional

from sqlalchemy.orm import Session

from backend.app.models.brain import Brain
from backend.app.schemas.brain import BrainCreate, BrainUpdate


def create_brain(db: Session, payload: BrainCreate) -> Brain:
    brain = Brain(name=payload.name, description=payload.description, domain=payload.domain)
    db.add(brain)
    db.commit()
    db.refresh(brain)
    return brain


def get_brain(db: Session, brain_id: str) -> Optional[Brain]:
    return db.query(Brain).filter(Brain.id == brain_id).first()


def get_brain_by_name(db: Session, name: str) -> Optional[Brain]:
    return db.query(Brain).filter(Brain.name == name).first()


def list_brains(db: Session) -> List[Brain]:
    return db.query(Brain).order_by(Brain.created_at.desc()).all()


def update_brain(db: Session, brain_id: str, payload: BrainUpdate) -> Optional[Brain]:
    brain = get_brain(db, brain_id)
    if brain is None:
        return None
    for field, value in payload.model_dump(exclude_none=True).items():
        setattr(brain, field, value)
    brain.updated_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(brain)
    return brain


def delete_brain(db: Session, brain_id: str) -> bool:
    brain = get_brain(db, brain_id)
    if brain is None:
        return False
    db.delete(brain)
    db.commit()
    return True
