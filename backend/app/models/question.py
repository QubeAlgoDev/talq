from __future__ import annotations

import uuid
from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, Integer, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, UUIDPrimaryKey

if TYPE_CHECKING:
    from app.models.panel import Panel
    from app.models.take import Take


class Question(Base, UUIDPrimaryKey, TimestampMixin):
    __tablename__ = "questions"

    panel_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("panels.id", ondelete="CASCADE"), nullable=False, index=True
    )
    position: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    text: Mapped[str] = mapped_column(Text, nullable=False)
    reference: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Relationships
    panel: Mapped[Panel] = relationship("Panel", back_populates="questions")
    takes: Mapped[list[Take]] = relationship(
        "Take", back_populates="question", cascade="all, delete-orphan"
    )
