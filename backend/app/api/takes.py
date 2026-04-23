from __future__ import annotations

import asyncio
import uuid

from fastapi import APIRouter, BackgroundTasks, HTTPException, Request, status
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from sse_starlette.sse import EventSourceResponse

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
from app.services.rate_limiter import check_rate_limit

router = APIRouter(tags=["takes"])


@router.post(
    "/questions/{question_id}/takes/upload-url",
    response_model=UploadUrlResponse,
)
async def get_upload_url(question_id: uuid.UUID, user: CurrentUser, db: DB):
    """Get a presigned URL to upload audio for a new take."""
    # Verify question exists and belongs to user
    result = await db.execute(
        select(Question).where(Question.id == question_id).options(selectinload(Question.panel))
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
    # Rate limit check
    allowed, retry_after = await check_rate_limit(str(user.id), user.plan.value)
    if not allowed:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=f"Rate limited. Retry after {retry_after}s.",
            headers={"Retry-After": str(retry_after)},
        )

    result = await db.execute(select(Take).where(Take.id == take_id, Take.user_id == user.id))
    take = result.scalar_one_or_none()
    if not take:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Take not found")

    take.duration_sec = body.duration_sec
    take.status = TakeStatus.TRANSCRIBING
    await db.flush()

    # Enqueue transcription + scoring as a background task
    from app.workers.take_processor import process_take

    background_tasks.add_task(process_take, take.id, user.id)

    return TakeFinalizeResponse(take_id=take.id, status=take.status.value)


@router.get("/takes/{take_id}", response_model=TakeResponse)
async def get_take(take_id: uuid.UUID, user: CurrentUser, db: DB):
    """Get a take's current status and results."""
    result = await db.execute(select(Take).where(Take.id == take_id, Take.user_id == user.id))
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


@router.get("/takes/{take_id}/events")
async def take_events(take_id: uuid.UUID, request: Request, user: CurrentUser, db: DB):
    """SSE stream for take status changes. Clients subscribe after finalize."""
    # Verify ownership
    result = await db.execute(select(Take).where(Take.id == take_id, Take.user_id == user.id))
    take = result.scalar_one_or_none()
    if not take:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Take not found")

    async def event_generator():
        from app.db.session import async_session_factory

        last_status = take.status.value
        while True:
            if await request.is_disconnected():
                break

            async with async_session_factory() as poll_db:
                result = await poll_db.execute(select(Take).where(Take.id == take_id))
                current = result.scalar_one_or_none()
                if not current:
                    break

                if current.status.value != last_status:
                    last_status = current.status.value
                    yield {
                        "event": "status_change",
                        "data": f'{{"status": "{last_status}"}}',
                    }

                if current.status in (TakeStatus.COMPLETED, TakeStatus.FAILED):
                    if current.status == TakeStatus.COMPLETED:
                        audio_url = None
                        if current.audio_s3_key:
                            audio_url = generate_download_url(current.audio_s3_key)
                        import json

                        take_data = {
                            "id": str(current.id),
                            "status": current.status.value,
                            "scores": current.scores,
                            "feedback": current.feedback,
                            "coaching_cues": current.coaching_cues,
                            "model_used": current.model_used,
                        }
                        yield {
                            "event": "completed",
                            "data": json.dumps(take_data),
                        }
                    break

            await asyncio.sleep(2)

    return EventSourceResponse(event_generator())
