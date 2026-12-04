from __future__ import annotations

import uuid
from datetime import datetime, timezone
from enum import Enum
from typing import Optional, TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.core.database import Base

if TYPE_CHECKING:
    from backend.app.models.brain import Brain


class KnowledgeStatus(str, Enum):
    proposal = "proposal"
    approved = "approved"
    deployed = "deployed"
    superseded = "superseded"
    retracted = "retracted"


class KnowledgeRevision(Base):
    __tablename__ = "knowledge_revisions"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    brain_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("brains.id", ondelete="CASCADE"), nullable=False, index=True
    )
    chunk_id: Mapped[Optional[str]] = mapped_column(String(36), nullable=True)
    statement: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(
        String(32), default=KnowledgeStatus.proposal.value, nullable=False
    )
    effective_date: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    superseded_by: Mapped[Optional[str]] = mapped_column(String(36), nullable=True)

    brain: Mapped["Brain"] = relationship(back_populates="revisions")
