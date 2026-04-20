from __future__ import annotations

import uuid
from datetime import datetime

from pydantic import BaseModel


class OrgResponse(BaseModel):
    id: uuid.UUID
    name: str
    seat_limit: int
    created_at: datetime

    model_config = {"from_attributes": True}


class MemberResponse(BaseModel):
    user_id: uuid.UUID
    email: str
    role: str
    created_at: datetime


class InviteMemberRequest(BaseModel):
    email: str
    role: str = "member"


class ByoKeysRequest(BaseModel):
    claude_api_key: str | None = None
    openai_api_key: str | None = None
    gemini_api_key: str | None = None
    preferred_model: str | None = None


class ByoKeysResponse(BaseModel):
    has_claude: bool
    has_openai: bool
    has_gemini: bool
    preferred_model: str | None = None


class OrgAnalyticsResponse(BaseModel):
    speakers: int
    takes: int
    avg_scores_by_dimension: dict[str, float]
    trending: list[dict]
