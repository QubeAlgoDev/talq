from __future__ import annotations

import enum
import uuid
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, Enum, ForeignKey, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, UUIDPrimaryKey

if TYPE_CHECKING:
    from app.models.org import Org
    from app.models.panel import Panel
    from app.models.subscription import Subscription
    from app.models.take import Take


class PlanType(str, enum.Enum):
    FREE = "free"
    PRO = "pro"
    ENTERPRISE = "enterprise"


class User(Base, UUIDPrimaryKey, TimestampMixin):
    __tablename__ = "users"

    email: Mapped[str] = mapped_column(String(320), unique=True, nullable=False, index=True)
    auth_provider_id: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    plan: Mapped[PlanType] = mapped_column(
        Enum(PlanType), default=PlanType.FREE, nullable=False
    )
    trial_started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    org_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("orgs.id"), nullable=True
    )

    # Relationships
    org: Mapped[Org | None] = relationship("Org", back_populates="users")
    panels: Mapped[list[Panel]] = relationship("Panel", back_populates="user", cascade="all, delete-orphan")
    takes: Mapped[list[Take]] = relationship("Take", back_populates="user")
    subscriptions: Mapped[list[Subscription]] = relationship("Subscription", back_populates="user")
