from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any

from pydantic import BaseModel


class UploadUrlResponse(BaseModel):
    upload_url: str
    take_id: uuid.UUID


class TakeFinalizeRequest(BaseModel):
    duration_sec: int


class TakeFinalizeResponse(BaseModel):
    take_id: uuid.UUID
    status: str


class Scores(BaseModel):
    delivery: int
    structure: int
    presence: int
    recall: int


class TakeResponse(BaseModel):
    id: uuid.UUID
    question_id: uuid.UUID
    user_id: uuid.UUID
    status: str
    duration_sec: int | None = None
    transcript_text: str | None = None
    audio_url: str | None = None
    scores: Scores | None = None
    feedback: str | None = None
    coaching_cues: list[str] | None = None
    model_used: str | None = None
    created_at: datetime

    model_config = {"from_attributes": True}


class TakeEvent(BaseModel):
    event: str  # "status_change" | "completed"
    status: str | None = None
    take: TakeResponse | None = None
