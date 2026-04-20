from __future__ import annotations

import uuid

from fastapi import APIRouter, BackgroundTasks, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.api.deps import DB, CurrentUser
from app.integrations.storage import generate_download_url, generate_upload_url
from app.models.question import Question
from app.models.take import Take, TakeStatus
from app.schemas.takes import (
    TakeFinalizeRequest,
    TakeFinalizeResponse,
    TakeResponse,
    UploadUrlResponse,
)

router = APIRouter(tags=["takes"])


@router.post(
    "/questions/{question_id}/takes/upload-url",
    response_model=UploadUrlResponse,
)
async def get_upload_url(question_id: uuid.UUID, user: CurrentUser, db: DB):
    """Get a presigned URL to upload audio for a new take."""
    # Verify question exists and belongs to user
    result = await db.execute(
        select(Question)
        .where(Question.id == question_id)
        .options(selectinload(Question.panel))
    )
    question = result.scalar_one_or_none()
    if not question or question.panel.user_id != user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Question not found")

    # Create take record
    take = Take(
        question_id=question_id,
        user_id=user.id,
        status=TakeStatus.UPLOADING,
    )
    db.add(take)
    await db.flush()

    upload_url, s3_key = generate_upload_url(take.id)
    take.audio_s3_key = s3_key
    await db.flush()

    return UploadUrlResponse(upload_url=upload_url, take_id=take.id)


@router.post("/takes/{take_id}/finalize", response_model=TakeFinalizeResponse)
async def finalize_take(
    take_id: uuid.UUID,
    body: TakeFinalizeRequest,
    user: CurrentUser,
    db: DB,
    background_tasks: BackgroundTasks,
):
    """Finalize an uploaded take — triggers transcription + scoring."""
    result = await db.execute(
        select(Take).where(Take.id == take_id, Take.user_id == user.id)
    )
    take = result.scalar_one_or_none()
    if not take:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Take not found")

    take.duration_sec = body.duration_sec
    take.status = TakeStatus.TRANSCRIBING
    await db.flush()

    # Enqueue transcription + scoring as a background task
    background_tasks.add_task(_process_take, take.id, user.id)

    return TakeFinalizeResponse(take_id=take.id, status=take.status.value)


async def _process_take(take_id: uuid.UUID, user_id: uuid.UUID) -> None:
    """Background task: transcribe then score a take."""
    from app.db.session import async_session_factory
    from app.models.user import User
    from app.services.scoring import score
    from app.services.transcription import transcribe

    async with async_session_factory() as db:
        try:
            result = await db.execute(select(Take).where(Take.id == take_id))
            take = result.scalar_one()

            result = await db.execute(select(User).where(User.id == user_id))
            user = result.scalar_one()

            result = await db.execute(
                select(Question).where(Question.id == take.question_id)
            )
            question = result.scalar_one()

            # Step 1: Transcribe
            await transcribe(db, user, take)

            # Step 2: Score
            await score(db, user, take, question.text, question.reference)

            await db.commit()
        except Exception as e:
            take.status = TakeStatus.FAILED
            await db.commit()
            raise


@router.get("/takes/{take_id}", response_model=TakeResponse)
async def get_take(take_id: uuid.UUID, user: CurrentUser, db: DB):
    """Get a take's current status and results."""
    result = await db.execute(
        select(Take).where(Take.id == take_id, Take.user_id == user.id)
    )
    take = result.scalar_one_or_none()
    if not take:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Take not found")

    audio_url = None
    if take.audio_s3_key:
        audio_url = generate_download_url(take.audio_s3_key)

    return TakeResponse(
        id=take.id,
        question_id=take.question_id,
        user_id=take.user_id,
        status=take.status.value,
        duration_sec=take.duration_sec,
        transcript_text=take.transcript_text,
        audio_url=audio_url,
        scores=take.scores,
        feedback=take.feedback,
        coaching_cues=take.coaching_cues,
        model_used=take.model_used,
        created_at=take.created_at,
    )
