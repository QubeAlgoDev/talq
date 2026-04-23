from __future__ import annotations

import logging
from datetime import UTC, datetime

from fastapi import APIRouter, HTTPException, Request, status
from sqlalchemy import select

from app.db.session import async_session_factory
from app.integrations import stripe_client
from app.models.booster import Booster
from app.models.subscription import PaymentProvider, Subscription, SubscriptionStatus
from app.models.user import PlanType, User
from app.services import analytics
from app.services.pricing import BOOSTER_TAKES

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/webhooks", tags=["webhooks"])


@router.post("/stripe")
async def stripe_webhook(request: Request):
    """Handle Stripe webhook events (subscription + booster payments)."""
    payload = await request.body()
    sig = request.headers.get("stripe-signature", "")

    try:
        event = stripe_client.verify_webhook(payload, sig)
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid signature"
        ) from None

    event_type = event["type"]

    async with async_session_factory() as db:
        if event_type == "checkout.session.completed":
            session = event["data"]["object"]
            user_id = session["metadata"].get("user_id")

            if session["metadata"].get("type") == "booster":
                # Booster purchase
                result = await db.execute(select(User).where(User.id == user_id))
                user = result.scalar_one_or_none()
                if user:
                    now = datetime.now(UTC)
                    # Valid until end of current billing month
                    if now.month == 12:
                        valid_until = now.replace(year=now.year + 1, month=1, day=1)
                    else:
                        valid_until = now.replace(month=now.month + 1, day=1)

                    booster = Booster(
                        user_id=user.id,
                        amount_takes=BOOSTER_TAKES,
                        valid_until=valid_until,
                        takes_remaining=BOOSTER_TAKES,
                    )
                    db.add(booster)
                    analytics.track_booster_purchase(user.id)
            else:
                # Subscription created
                await _handle_subscription_created(db, session)

        elif event_type == "customer.subscription.updated":
            sub_data = event["data"]["object"]
            await _handle_subscription_updated(db, sub_data)

        elif event_type == "customer.subscription.deleted":
            sub_data = event["data"]["object"]
            await _handle_subscription_deleted(db, sub_data)

        await db.commit()

    return {"received": True}


async def _handle_subscription_created(db, session):
    user_id = session["metadata"].get("user_id")
    if not user_id:
        return

    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user:
        return

    sub = Subscription(
        user_id=user.id,
        provider=PaymentProvider.STRIPE,
        plan="pro",
        period_start=datetime.fromtimestamp(session.get("current_period_start", 0), tz=UTC),
        period_end=datetime.fromtimestamp(session.get("current_period_end", 0), tz=UTC),
        status=SubscriptionStatus.ACTIVE,
        external_id=session.get("subscription", session["id"]),
    )
    db.add(sub)
    old_plan = user.plan.value
    user.plan = PlanType.PRO
    await db.flush()
    analytics.track_upgrade(user.id, old_plan, "pro")


async def _handle_subscription_updated(db, sub_data):
    result = await db.execute(
        select(Subscription).where(Subscription.external_id == sub_data["id"])
    )
    sub = result.scalar_one_or_none()
    if sub:
        sub.period_start = datetime.fromtimestamp(sub_data.get("current_period_start", 0), tz=UTC)
        sub.period_end = datetime.fromtimestamp(sub_data.get("current_period_end", 0), tz=UTC)
        status_map = {
            "active": SubscriptionStatus.ACTIVE,
            "past_due": SubscriptionStatus.PAST_DUE,
            "canceled": SubscriptionStatus.CANCELED,
        }
        sub.status = status_map.get(sub_data["status"], SubscriptionStatus.ACTIVE)
        await db.flush()


async def _handle_subscription_deleted(db, sub_data):
    result = await db.execute(
        select(Subscription).where(Subscription.external_id == sub_data["id"])
    )
    sub = result.scalar_one_or_none()
    if sub:
        sub.status = SubscriptionStatus.EXPIRED
        # Downgrade user to free
        result = await db.execute(select(User).where(User.id == sub.user_id))
        user = result.scalar_one_or_none()
        if user:
            user.plan = PlanType.FREE
        await db.flush()


@router.post("/revenuecat")
async def revenuecat_webhook(request: Request):
    """Handle RevenueCat webhook events (mobile IAP)."""
    from app.integrations.revenuecat import verify_webhook as verify_rc

    payload = await request.body()
    sig = request.headers.get("x-revenuecat-signature", "")

    if not verify_rc(payload, sig):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid signature")

    # TODO: Implement RevenueCat event handling (similar to Stripe)
    return {"received": True}


@router.post("/clerk")
async def clerk_webhook(request: Request):
    """Handle Clerk webhook events (user created/updated/deleted)."""
    # TODO: Verify Svix signature and handle user lifecycle events
    return {"received": True}
