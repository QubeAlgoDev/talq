from __future__ import annotations

import enum
import uuid
from typing import TYPE_CHECKING

from sqlalchemy import Enum, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, UUIDPrimaryKey

if TYPE_CHECKING:
    from app.models.panel import Panel
    from app.models.user import User


class OrgRole(str, enum.Enum):
    OWNER = "owner"
    ADMIN = "admin"
    MEMBER = "member"


class Org(Base, UUIDPrimaryKey, TimestampMixin):
    __tablename__ = "orgs"

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    sso_config: Mapped[str | None] = mapped_column(Text, nullable=True)
    byo_keys_config: Mapped[str | None] = mapped_column(Text, nullable=True)  # encrypted JSON
    seat_limit: Mapped[int] = mapped_column(Integer, default=10, nullable=False)

    # Relationships
    users: Mapped[list[User]] = relationship("User", back_populates="org")
    memberships: Mapped[list[Membership]] = relationship(
        "Membership", back_populates="org", cascade="all, delete-orphan"
    )
    panels: Mapped[list[Panel]] = relationship("Panel", back_populates="org")


class Membership(Base, TimestampMixin):
    __tablename__ = "memberships"

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), primary_key=True
    )
    org_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("orgs.id"), primary_key=True
    )
    role: Mapped[OrgRole] = mapped_column(Enum(OrgRole), default=OrgRole.MEMBER, nullable=False)

    # Relationships
    user: Mapped[User] = relationship("User")
    org: Mapped[Org] = relationship("Org", back_populates="memberships")
