"""Transcription service — wraps OpenAI Whisper for audio-to-text."""

from __future__ import annotations

import logging
import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.integrations.storage import download_audio_to_tempfile
from app.models.take import Take, TakeStatus
from app.models.usage import EventType
from app.models.user import User
from app.services import usage

logger = logging.getLogger(__name__)


async def transcribe(
    db: AsyncSession,
    user: User,
    take: Take,
) -> str:
    """Transcribe the audio for a take using Whisper.

    Updates take.transcript_text and take.status in place.
    Returns the transcript text.
    """
    from app.integrations.ai_providers import get_whisper_client

    take.status = TakeStatus.TRANSCRIBING
    await db.flush()

    # Charge for transcription
    ledger_entry = await usage.charge(
        db, user, take.id, EventType.TRANSCRIPTION
    )

    try:
        audio_path = await download_audio_to_tempfile(take.audio_s3_key)
        client = get_whisper_client()
        transcript = await client.transcribe(audio_path)
    except Exception:
        await usage.reverse(db, ledger_entry.id)
        take.status = TakeStatus.FAILED
        await db.flush()
        raise

    take.transcript_text = transcript
    take.status = TakeStatus.SCORING
    await db.flush()

    return transcript
