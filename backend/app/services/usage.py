"""Usage metering — the single point of truth for allocation tracking.

Every AI scoring call MUST go through charge() and can be reversed via reverse().
No side channels. See docs/ARCHITECTURE.md for the critical path.
"""

from __future__ import annotations

import uuid
from datetime import datetime, timezone

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.booster import Booster
from app.models.take import Take
from app.models.usage import AllocationType, EventType, UsageLedger
from app.models.user import PlanType, User
from app.services import pricing


class UsageLimitExceeded(Exception):
    def __init__(self, title: str, detail: str, reset_at: datetime) -> None:
        self.title = title
        self.detail = detail
        self.reset_at = reset_at
        super().__init__(detail)


async def get_period_bounds(user: User) -> tuple[datetime, datetime]:
    """Return (period_start, period_end) for the current billing period."""
    now = datetime.now(timezone.utc)
    if user.plan == PlanType.FREE:
        # Free: trial window from trial_started_at
        start = user.trial_started_at or user.created_at
        from datetime import timedelta
        end = start + timedelta(days=pricing.FREE_TRIAL_DAYS)
        return start, end
    # Pro/Enterprise: calendar month
    period_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    if now.month == 12:
        period_end = period_start.replace(year=now.year + 1, month=1)
    else:
        period_end = period_start.replace(month=now.month + 1)
    return period_start, period_end


async def get_takes_used(db: AsyncSession, user_id: uuid.UUID, since: datetime) -> int:
    """Count takes used since a given timestamp."""
    result = await db.execute(
        select(func.count(UsageLedger.id))
        .where(UsageLedger.user_id == user_id)
        .where(UsageLedger.event_type == EventType.SCORING)
        .where(UsageLedger.created_at >= since)
    )
    return result.scalar_one()


async def get_daily_used(db: AsyncSession, user_id: uuid.UUID) -> int:
    """Count takes used today."""
    today_start = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)
    return await get_takes_used(db, user_id, today_start)


async def get_active_boosters(db: AsyncSession, user_id: uuid.UUID) -> int:
    """Count active boosters with remaining takes."""
    now = datetime.now(timezone.utc)
    result = await db.execute(
        select(func.count(Booster.id))
        .where(Booster.user_id == user_id)
        .where(Booster.valid_until > now)
        .where(Booster.takes_remaining > 0)
    )
    return result.scalar_one()


async def get_current_usage(db: AsyncSession, user: User) -> dict:
    """Build the full usage summary for the current period."""
    period_start, period_end = await get_period_bounds(user)
    takes_used = await get_takes_used(db, user.id, period_start)
    daily_used = await get_daily_used(db, user.id)
    included = pricing.takes_included(user.plan.value)
    boosters = await get_active_boosters(db, user.id)

    return {
        "plan": user.plan.value,
        "period_start": period_start,
        "period_end": period_end,
        "takes_used": takes_used,
        "takes_included": included,
        "takes_remaining": max(0, included - takes_used),
        "daily_used": daily_used,
        "daily_cap": pricing.daily_cap(user.plan.value),
        "boosters_active": boosters,
        "rate_limited_until": None,
    }


async def check_can_score(db: AsyncSession, user: User) -> None:
    """Raise UsageLimitExceeded if the user cannot score right now."""
    usage = await get_current_usage(db, user)

    if usage["takes_remaining"] <= 0 and usage["boosters_active"] == 0:
        remaining_days = (usage["period_end"] - datetime.now(timezone.utc)).days
        raise UsageLimitExceeded(
            title="Monthly allocation reached",
            detail=(
                f"You've used all {usage['takes_included']} takes for this month. "
                f"Add 500 more for $9.99 or wait {remaining_days} days until reset."
            ),
            reset_at=usage["period_end"],
        )

    if usage["daily_used"] >= usage["daily_cap"]:
        tomorrow = datetime.now(timezone.utc).replace(
            hour=0, minute=0, second=0, microsecond=0
        )
        from datetime import timedelta
        tomorrow += timedelta(days=1)
        raise UsageLimitExceeded(
            title="Daily cap reached",
            detail=f"You've used {usage['daily_used']} takes today. Try again tomorrow.",
            reset_at=tomorrow,
        )


def _determine_allocation_type(user: User) -> AllocationType:
    if user.plan == PlanType.FREE:
        return AllocationType.TRIAL
    if user.plan == PlanType.ENTERPRISE:
        return AllocationType.BYO
    return AllocationType.MONTHLY


async def charge(
    db: AsyncSession,
    user: User,
    take_id: uuid.UUID,
    event_type: EventType,
    tokens_in: int = 0,
    tokens_out: int = 0,
    cost_usd: float = 0.0,
) -> UsageLedger:
    """Debit the user's allocation. Call BEFORE the AI model call."""
    await check_can_score(db, user)

    entry = UsageLedger(
        user_id=user.id,
        take_id=take_id,
        event_type=event_type,
        allocation_type=_determine_allocation_type(user),
        tokens_in=tokens_in,
        tokens_out=tokens_out,
        cost_usd=cost_usd,
    )
    db.add(entry)
    await db.flush()
    return entry


async def reverse(db: AsyncSession, ledger_entry_id: uuid.UUID) -> None:
    """Reverse a charge if the AI model call fails."""
    result = await db.execute(
        select(UsageLedger).where(UsageLedger.id == ledger_entry_id)
    )
    entry = result.scalar_one_or_none()
    if entry:
        await db.delete(entry)
        await db.flush()
