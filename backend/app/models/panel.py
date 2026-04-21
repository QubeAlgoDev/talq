from __future__ import annotations

import uuid
from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, UUIDPrimaryKey

if TYPE_CHECKING:
    from app.models.org import Org
    from app.models.question import Question
    from app.models.user import User


class Panel(Base, UUIDPrimaryKey, TimestampMixin):
    __tablename__ = "panels"

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), nullable=False, index=True
    )
    org_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("orgs.id"), nullable=True
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    event: Mapped[str | None] = mapped_column(String(255), nullable=True)

    # Relationships
    user: Mapped[User] = relationship("User", back_populates="panels")
    org: Mapped[Org | None] = relationship("Org", back_populates="panels")
    questions: Mapped[list[Question]] = relationship(
        "Question",
        back_populates="panel",
        cascade="all, delete-orphan",
        order_by="Question.position",
    )
