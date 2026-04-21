"""Tests for takes endpoints — upload URL, finalize, get."""

import uuid

import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.panel import Panel
from app.models.question import Question
from app.models.take import Take, TakeStatus
from app.models.user import User


@pytest.fixture
async def panel_with_question(db: AsyncSession, test_user: User):
    """Create a panel with one question for take tests."""
    panel = Panel(user_id=test_user.id, name="Take Test Panel")
    db.add(panel)
    await db.flush()

    question = Question(panel_id=panel.id, position=0, text="Test question?")
    db.add(question)
    await db.flush()

    return panel, question


@pytest.mark.asyncio
async def test_get_upload_url(
    client: AsyncClient,
    test_user: User,
    mock_clerk_verify,
    auth_headers,
    mock_storage,
    panel_with_question,
):
    _, question = panel_with_question
    response = await client.post(
        f"/questions/{question.id}/takes/upload-url",
        headers=auth_headers,
    )
    assert response.status_code == 200
    data = response.json()
    assert "upload_url" in data
    assert "take_id" in data


@pytest.mark.asyncio
async def test_finalize_take(
    client: AsyncClient,
    db: AsyncSession,
    test_user: User,
    mock_clerk_verify,
    auth_headers,
    mock_storage,
    panel_with_question,
):
    _, question = panel_with_question

    # Create a take directly
    take = Take(
        question_id=question.id,
        user_id=test_user.id,
        status=TakeStatus.UPLOADING,
        audio_s3_key="takes/test/audio.webm",
    )
    db.add(take)
    await db.flush()

    response = await client.post(
        f"/takes/{take.id}/finalize",
        json={"duration_sec": 72},
        headers=auth_headers,
    )
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "transcribing"


@pytest.mark.asyncio
async def test_get_take(
    client: AsyncClient,
    db: AsyncSession,
    test_user: User,
    mock_clerk_verify,
    auth_headers,
    mock_storage,
    panel_with_question,
):
    _, question = panel_with_question

    take = Take(
        question_id=question.id,
        user_id=test_user.id,
        status=TakeStatus.COMPLETED,
        duration_sec=60,
        transcript_text="Test transcript",
        scores={"delivery": 85, "structure": 78, "presence": 90, "recall": 72},
        feedback="Good job",
        coaching_cues=["Be more concise"],
        model_used="claude-haiku-4-5-20251001",
        audio_s3_key="takes/test/audio.webm",
    )
    db.add(take)
    await db.flush()

    response = await client.get(f"/takes/{take.id}", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "completed"
    assert data["scores"]["delivery"] == 85
    assert len(data["coaching_cues"]) == 1


@pytest.mark.asyncio
async def test_get_take_not_found(
    client: AsyncClient, test_user: User, mock_clerk_verify, auth_headers
):
    response = await client.get(f"/takes/{uuid.uuid4()}", headers=auth_headers)
    assert response.status_code == 404
