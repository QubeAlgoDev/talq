"""Tests for usage metering — the critical ledger path."""

import uuid
from datetime import datetime, timedelta, timezone

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.usage import EventType, UsageLedger
from app.models.user import PlanType, User
from app.services import pricing
from app.services.usage import (
    UsageLimitExceeded,
    charge,
    check_can_score,
    get_current_usage,
    get_takes_used,
    reverse,
)


@pytest.mark.asyncio
async def test_charge_creates_ledger_entry(db: AsyncSession, test_user: User):
    take_id = uuid.uuid4()
    entry = await charge(db, test_user, take_id, EventType.SCORING)

    assert entry.user_id == test_user.id
    assert entry.take_id == take_id
    assert entry.event_type == EventType.SCORING


@pytest.mark.asyncio
async def test_reverse_removes_ledger_entry(db: AsyncSession, test_user: User):
    take_id = uuid.uuid4()
    entry = await charge(db, test_user, take_id, EventType.SCORING)
    entry_id = entry.id

    await reverse(db, entry_id)

    # Verify it's gone
    from sqlalchemy import select
    result = await db.execute(
        select(UsageLedger).where(UsageLedger.id == entry_id)
    )
    assert result.scalar_one_or_none() is None


@pytest.mark.asyncio
async def test_free_user_hits_cap(db: AsyncSession, test_user: User):
    # Burn through all free takes
    for _ in range(pricing.FREE_TOTAL_TAKES):
        await charge(db, test_user, uuid.uuid4(), EventType.SCORING)

    with pytest.raises(UsageLimitExceeded) as exc_info:
        await check_can_score(db, test_user)

    assert "allocation reached" in exc_info.value.title.lower() or "cap" in exc_info.value.title.lower()


@pytest.mark.asyncio
async def test_usage_summary(db: AsyncSession, test_user: User):
    usage = await get_current_usage(db, test_user)

    assert usage["plan"] == "free"
    assert usage["takes_included"] == pricing.FREE_TOTAL_TAKES
    assert usage["daily_cap"] == pricing.FREE_DAILY_CAP
    assert usage["takes_used"] >= 0


@pytest.mark.asyncio
async def test_pro_user_has_higher_allocation(db: AsyncSession, pro_user: User):
    usage = await get_current_usage(db, pro_user)

    assert usage["plan"] == "pro"
    assert usage["takes_included"] == pricing.PRO_TAKES_PER_MONTH
    assert usage["daily_cap"] == pricing.PRO_DAILY_SOFT_CAP
