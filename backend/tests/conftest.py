"""Shared test fixtures — real Postgres, mocked AI providers, test client."""

from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import AsyncGenerator
from unittest.mock import AsyncMock, patch

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.config import settings
from app.db.session import get_db
from app.main import create_app
from app.models import Base
from app.models.user import PlanType, User

# Use test database — configured via APP_ENV=testing or DATABASE_URL override
TEST_DATABASE_URL = settings.database_url


@pytest.fixture(scope="session")
def anyio_backend():
    return "asyncio"


@pytest.fixture(scope="session")
async def engine():
    engine = create_async_engine(TEST_DATABASE_URL, echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield engine
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    await engine.dispose()


@pytest.fixture
async def db(engine) -> AsyncGenerator[AsyncSession, None]:
    session_factory = async_sessionmaker(engine, expire_on_commit=False)
    async with session_factory() as session:
        yield session
        await session.rollback()


@pytest.fixture
async def app(db: AsyncSession):
    application = create_app()

    async def override_get_db():
        yield db

    application.dependency_overrides[get_db] = override_get_db
    return application


@pytest.fixture
async def client(app) -> AsyncGenerator[AsyncClient, None]:
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
    ) as c:
        yield c


@pytest.fixture
async def test_user(db: AsyncSession) -> User:
    """Create a free-tier test user."""
    user = User(
        id=uuid.uuid4(),
        email=f"test-{uuid.uuid4().hex[:8]}@talq.app",
        auth_provider_id=f"clerk_{uuid.uuid4().hex}",
        plan=PlanType.FREE,
        trial_started_at=datetime.now(timezone.utc),
    )
    db.add(user)
    await db.flush()
    return user


@pytest.fixture
async def pro_user(db: AsyncSession) -> User:
    """Create a pro-tier test user."""
    user = User(
        id=uuid.uuid4(),
        email=f"pro-{uuid.uuid4().hex[:8]}@talq.app",
        auth_provider_id=f"clerk_{uuid.uuid4().hex}",
        plan=PlanType.PRO,
        trial_started_at=datetime.now(timezone.utc),
    )
    db.add(user)
    await db.flush()
    return user


@pytest.fixture
def auth_headers(test_user: User):
    """Return auth headers that bypass Clerk verification in tests."""
    return {"Authorization": f"Bearer test_token_{test_user.auth_provider_id}"}


@pytest.fixture
def mock_clerk_verify(test_user: User):
    """Mock Clerk JWT verification to return the test user's auth_provider_id."""
    with patch("app.api.deps.verify_clerk_token", new_callable=AsyncMock) as mock:
        mock.return_value = {"sub": test_user.auth_provider_id, "email": test_user.email}
        yield mock


@pytest.fixture
def mock_ai_scoring():
    """Mock AI provider to return canned scoring results."""
    import json

    canned = json.dumps({
        "scores": {"delivery": 85, "structure": 78, "presence": 90, "recall": 72},
        "feedback": "Strong opening with clear authority. Tighten the middle section.",
        "coaching_cues": [
            "Lead with the outcome in your first sentence.",
            "Hold the pause at 0:32 — it builds tension.",
            "Drop the filler word at the 45-second mark.",
        ],
    })

    with patch("app.integrations.ai_providers.ClaudeProvider.complete", new_callable=AsyncMock) as mock:
        mock.return_value = canned
        yield mock


@pytest.fixture
def mock_whisper():
    """Mock Whisper transcription."""
    with patch(
        "app.integrations.ai_providers.WhisperClient.transcribe", new_callable=AsyncMock
    ) as mock:
        mock.return_value = "AI governance is really three conversations happening at once."
        yield mock


@pytest.fixture
def mock_storage():
    """Mock S3/R2 storage operations."""
    with patch("app.integrations.storage.generate_upload_url") as upload_mock, \
         patch("app.integrations.storage.generate_download_url") as download_mock, \
         patch("app.integrations.storage.download_audio_to_tempfile", new_callable=AsyncMock) as dl_mock:
        upload_mock.return_value = ("https://r2.test/upload", "takes/test/audio.webm")
        download_mock.return_value = "https://r2.test/download"
        dl_mock.return_value = "/tmp/test_audio.webm"
        yield {
            "upload": upload_mock,
            "download": download_mock,
            "download_file": dl_mock,
        }
