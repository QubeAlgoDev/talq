from __future__ import annotations

import uuid
from datetime import datetime

from pydantic import BaseModel, EmailStr


class AuthExchangeRequest(BaseModel):
    clerk_token: str


class UsageSummary(BaseModel):
    plan: str
    takes_used: int
    takes_included: int
    takes_remaining: int
    daily_used: int
    daily_cap: int
    boosters_active: int
    rate_limited_until: datetime | None = None


class UserResponse(BaseModel):
    id: uuid.UUID
    email: str
    plan: str
    org_id: uuid.UUID | None = None
    created_at: datetime

    model_config = {"from_attributes": True}


class AuthExchangeResponse(BaseModel):
    user: UserResponse
    token: str


class AuthMeResponse(BaseModel):
    user: UserResponse
    plan: str
    usage: UsageSummary
