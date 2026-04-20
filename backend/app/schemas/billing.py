from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel


class PlanResponse(BaseModel):
    plan: str
    status: str
    period_end: datetime | None = None
    will_renew: bool = False


class CheckoutRequest(BaseModel):
    tier: str  # "pro_monthly" | "pro_annual"


class CheckoutResponse(BaseModel):
    stripe_checkout_url: str


class BoosterRequest(BaseModel):
    sku: str  # "pro_booster_500"


class BoosterResponse(BaseModel):
    checkout_url: str


class CancelResponse(BaseModel):
    status: str
    period_end: datetime
