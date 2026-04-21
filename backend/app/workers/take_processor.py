"""Background worker for take processing (transcription + scoring).

In dev, this runs as a FastAPI BackgroundTask.
In production, this should be driven by a Redis queue (e.g., arq or celery).
"""

from __future__ import annotations

import logging
import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import async_session_factory
from app.models.question import Question
from app.models.take import Take, TakeStatus
from app.models.user import User
from app.services.scoring import score
from app.services.transcription import transcribe

logger = logging.getLogger(__name__)


async def process_take(take_id: uuid.UUID, user_id: uuid.UUID) -> None:
    """Process a take: transcribe audio, then score the transcript.

    This is the main background job. It runs outside of the request
    lifecycle with its own DB session.
    """
    async with async_session_factory() as db:
        try:
            take = await _load(db, Take, take_id)
            user = await _load(db, User, user_id)
            question = await _load(db, Question, take.question_id)

            logger.info(
                "Processing take",
                extra={"take_id": str(take_id), "user_id": str(user_id)},
            )

            # Step 1: Transcribe
            await transcribe(db, user, take)
            logger.info("Transcription complete", extra={"take_id": str(take_id)})

            # Step 2: Score
            await score(db, user, take, question.text, question.reference)
            logger.info(
                "Scoring complete",
                extra={
                    "take_id": str(take_id),
                    "model_used": take.model_used,
                },
            )

            await db.commit()

        except Exception:
            logger.exception("Take processing failed", extra={"take_id": str(take_id)})
            # Mark take as failed
            try:
                take_result = await db.execute(select(Take).where(Take.id == take_id))
                failed_take = take_result.scalar_one_or_none()
                if failed_take:
                    failed_take.status = TakeStatus.FAILED
                    await db.commit()
            except Exception:
                logger.exception("Failed to mark take as failed")


async def _load(db: AsyncSession, model_class, record_id: uuid.UUID):
    result = await db.execute(select(model_class).where(model_class.id == record_id))
    obj = result.scalar_one_or_none()
    if not obj:
        raise ValueError(f"{model_class.__name__} {id} not found")
    return obj
