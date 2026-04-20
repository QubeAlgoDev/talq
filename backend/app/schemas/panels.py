from __future__ import annotations

import uuid
from datetime import datetime

from pydantic import BaseModel


class PanelCreate(BaseModel):
    name: str
    event: str | None = None


class PanelUpdate(BaseModel):
    name: str | None = None
    event: str | None = None


class PanelSummary(BaseModel):
    id: uuid.UUID
    name: str
    event: str | None
    created_at: datetime
    questions_count: int = 0
    best_avg_score: float | None = None

    model_config = {"from_attributes": True}


class QuestionResponse(BaseModel):
    id: uuid.UUID
    panel_id: uuid.UUID
    position: int
    text: str
    reference: str | None
    created_at: datetime

    model_config = {"from_attributes": True}


class PanelDetail(BaseModel):
    id: uuid.UUID
    name: str
    event: str | None
    created_at: datetime
    questions: list[QuestionResponse] = []

    model_config = {"from_attributes": True}
