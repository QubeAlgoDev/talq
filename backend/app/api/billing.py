from __future__ import annotations

from datetime import datetime, timezone

from fastapi import APIRouter, HTTPException, Request, status
from sqlalchemy import select

from app.api.deps import DB, CurrentUser
from app.integrations import stripe_client
from app.models.subscription import PaymentProvider, Subscription, SubscriptionStatus
from app.models.user import PlanType, User
from app.schemas.billing import (
    BoosterRequest,
    BoosterResponse,
    CancelResponse,
    CheckoutRequest,
    CheckoutResponse,
    PlanResponse,
)

router = APIRouter(prefix="/billing", tags=["billing"])


@router.get("/plan", response_model=PlanResponse)
async def get_plan(user: CurrentUser, db: DB):
    """Get the current user's billing plan."""
    result = await db.execute(
        select(Subscription)
        .where(Subscription.user_id == user.id, Subscription.status == SubscriptionStatus.ACTIVE)
        .order_by(Subscription.created_at.desc())
    )
    sub = result.scalar_one_or_none()

    return PlanResponse(
        plan=user.plan.value,
        status=sub.status.value if sub else "none",
        period_end=sub.period_end if sub else None,
        will_renew=sub.status == SubscriptionStatus.ACTIVE if sub else False,
    )


@router.post("/checkout", response_model=CheckoutResponse)
async def create_checkout(body: CheckoutRequest, user: CurrentUser):
    """Create a Stripe checkout session for Pro upgrade (web only)."""
    if body.tier not in ("pro_monthly", "pro_annual"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid tier")

    url = await stripe_client.create_checkout_session(
        user_id=str(user.id),
        email=user.email,
        tier=body.tier,
    )
    return CheckoutResponse(stripe_checkout_url=url)


@router.post("/booster", response_model=BoosterResponse)
async def purchase_booster(body: BoosterRequest, user: CurrentUser):
    """Purchase a booster pack."""
    if body.sku != "pro_booster_500":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid SKU")

    url = await stripe_client.create_booster_checkout(
        user_id=str(user.id),
        email=user.email,
    )
    return BoosterResponse(checkout_url=url)


@router.post("/cancel", response_model=CancelResponse)
async def cancel_subscription(user: CurrentUser, db: DB):
    """Cancel the current subscription (active until period end)."""
    result = await db.execute(
        select(Subscription)
        .where(Subscription.user_id == user.id, Subscription.status == SubscriptionStatus.ACTIVE)
    )
    sub = result.scalar_one_or_none()
    if not sub:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No active subscription")

    sub.status = SubscriptionStatus.CANCELED
    await db.flush()

    return CancelResponse(status="active_until", period_end=sub.period_end)
