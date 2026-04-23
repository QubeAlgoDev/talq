from __future__ import annotations

import uuid
from typing import Any

from fastapi import APIRouter, HTTPException, UploadFile, status

from app.api.deps import DB, CurrentUser
from app.models.panel import Panel
from app.services import analytics
from app.models.question import Question
from app.schemas.briefings import (
    BriefingAcceptRequest,
    BriefingAcceptResponse,
    BriefingDetailResponse,
    BriefingUploadResponse,
    ExtractedPanel,
    ExtractedQuestion,
)
from app.schemas.panels import PanelDetail, QuestionResponse
from app.services.extraction import extract_questions

router = APIRouter(prefix="/briefings", tags=["briefings"])

# In-memory store for extraction results.
# Production: store in Redis or a DB table.
_extraction_cache: dict[uuid.UUID, dict[str, Any]] = {}


@router.post("/upload", response_model=BriefingUploadResponse)
async def upload_briefing(file: UploadFile, user: CurrentUser, db: DB):
    """Upload a briefing document for question extraction."""
    content = await file.read()
    text = content.decode("utf-8", errors="replace")

    briefing_id = uuid.uuid4()

    try:
        result = await extract_questions(text)
        _extraction_cache[briefing_id] = {"status": "completed", "result": result}
        analytics.track_briefing_extraction(user.id, len(result.get("questions", [])))
    except Exception:
        _extraction_cache[briefing_id] = {"status": "failed", "result": None}
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Extraction failed",
        ) from None

    return BriefingUploadResponse(briefing_id=briefing_id, status="completed")


@router.get("/{briefing_id}", response_model=BriefingDetailResponse)
async def get_briefing(briefing_id: uuid.UUID, user: CurrentUser):
    """Get the status and extracted questions for a briefing."""
    cached = _extraction_cache.get(briefing_id)
    if not cached:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Briefing not found")

    extracted = None
    if cached["result"]:
        r = cached["result"]
        extracted = ExtractedPanel(
            name=r.get("panel_name", "Untitled Panel"),
            event=r.get("event"),
            questions=[
                ExtractedQuestion(text=q["text"], reference=q.get("reference"))
                for q in r.get("questions", [])
            ],
        )

    return BriefingDetailResponse(status=cached["status"], extracted_panel=extracted)


@router.post("/{briefing_id}/accept", response_model=BriefingAcceptResponse)
async def accept_briefing(
    briefing_id: uuid.UUID,
    body: BriefingAcceptRequest,
    user: CurrentUser,
    db: DB,
):
    """Accept extracted questions and create a panel from them."""
    cached = _extraction_cache.get(briefing_id)
    if not cached or not cached["result"]:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Briefing not found")

    result = cached["result"]
    panel_name = body.panel_name or result.get("panel_name", "Untitled Panel")
    event = body.event or result.get("event")

    # Create panel
    panel = Panel(user_id=user.id, org_id=user.org_id, name=panel_name, event=event)
    db.add(panel)
    await db.flush()

    # Create questions
    questions = []
    for i, q in enumerate(result.get("questions", [])):
        question = Question(
            panel_id=panel.id,
            position=i,
            text=q["text"],
            reference=q.get("reference"),
        )
        db.add(question)
        questions.append(question)

    await db.flush()

    # Clean up cache
    del _extraction_cache[briefing_id]

    return BriefingAcceptResponse(
        panel=PanelDetail(
            id=panel.id,
            name=panel.name,
            event=panel.event,
            created_at=panel.created_at,
            questions=[QuestionResponse.model_validate(q) for q in questions],
        )
    )
