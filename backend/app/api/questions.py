from __future__ import annotations

import uuid

from fastapi import APIRouter, HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.orm import selectinload

from app.api.deps import DB, CurrentUser
from app.models.panel import Panel
from app.models.question import Question
from app.schemas.panels import QuestionResponse
from app.schemas.questions import QuestionCreate, QuestionUpdate

router = APIRouter(prefix="/panels/{panel_id}/questions", tags=["questions"])


async def _get_panel(panel_id: uuid.UUID, user_id: uuid.UUID, db) -> Panel:
    result = await db.execute(
        select(Panel).where(Panel.id == panel_id, Panel.user_id == user_id)
    )
    panel = result.scalar_one_or_none()
    if not panel:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Panel not found")
    return panel


@router.post("", response_model=QuestionResponse, status_code=status.HTTP_201_CREATED)
async def create_question(
    panel_id: uuid.UUID, body: QuestionCreate, user: CurrentUser, db: DB
):
    """Add a question to a panel."""
    panel = await _get_panel(panel_id, user.id, db)

    # Get next position
    result = await db.execute(
        select(func.coalesce(func.max(Question.position), -1))
        .where(Question.panel_id == panel_id)
    )
    next_pos = result.scalar_one() + 1

    question = Question(
        panel_id=panel_id,
        position=next_pos,
        text=body.text,
        reference=body.reference,
    )
    db.add(question)
    await db.flush()
    return QuestionResponse.model_validate(question)


@router.get("/{question_id}", response_model=QuestionResponse)
async def get_question(
    panel_id: uuid.UUID, question_id: uuid.UUID, user: CurrentUser, db: DB
):
    """Get a question with its takes."""
    await _get_panel(panel_id, user.id, db)

    result = await db.execute(
        select(Question).where(Question.id == question_id, Question.panel_id == panel_id)
    )
    question = result.scalar_one_or_none()
    if not question:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Question not found")

    return QuestionResponse.model_validate(question)


@router.patch("/{question_id}", response_model=QuestionResponse)
async def update_question(
    panel_id: uuid.UUID, question_id: uuid.UUID,
    body: QuestionUpdate, user: CurrentUser, db: DB,
):
    """Update a question's text or reference."""
    await _get_panel(panel_id, user.id, db)

    result = await db.execute(
        select(Question).where(Question.id == question_id, Question.panel_id == panel_id)
    )
    question = result.scalar_one_or_none()
    if not question:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Question not found")

    if body.text is not None:
        question.text = body.text
    if body.reference is not None:
        question.reference = body.reference
    await db.flush()

    return QuestionResponse.model_validate(question)


@router.delete("/{question_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_question(
    panel_id: uuid.UUID, question_id: uuid.UUID, user: CurrentUser, db: DB
):
    """Delete a question."""
    await _get_panel(panel_id, user.id, db)

    result = await db.execute(
        select(Question).where(Question.id == question_id, Question.panel_id == panel_id)
    )
    question = result.scalar_one_or_none()
    if not question:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Question not found")

    await db.delete(question)
    await db.flush()
