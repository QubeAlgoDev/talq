from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel


class UsageCurrentResponse(BaseModel):
    plan: str
    period_start: datetime
    period_end: datetime
    takes_used: int
    takes_included: int
    takes_remaining: int
    daily_used: int
    daily_cap: int
    boosters_active: int
    rate_limited_until: datetime | None = None


class UsageLimitError(BaseModel):
    type: str = "https://talq.app/errors/usage-limit"
    title: str
    detail: str
    reset_at: datetime
    booster_offered: BoosterOffer | None = None


class BoosterOffer(BaseModel):
    sku: str
    price_cents: int


# Rebuild to resolve forward ref
UsageLimitError.model_rebuild()
