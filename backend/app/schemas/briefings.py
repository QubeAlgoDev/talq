from __future__ import annotations

import uuid

from pydantic import BaseModel

from app.schemas.panels import PanelDetail


class BriefingUploadResponse(BaseModel):
    briefing_id: uuid.UUID
    status: str


class ExtractedQuestion(BaseModel):
    text: str
    reference: str | None = None


class ExtractedPanel(BaseModel):
    name: str
    event: str | None = None
    questions: list[ExtractedQuestion]


class BriefingDetailResponse(BaseModel):
    status: str
    extracted_panel: ExtractedPanel | None = None


class BriefingAcceptRequest(BaseModel):
    panel_name: str | None = None
    event: str | None = None


class BriefingAcceptResponse(BaseModel):
    panel: PanelDetail
