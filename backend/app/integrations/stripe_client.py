"""Stripe integration — checkout sessions, webhooks, billing management."""

from __future__ import annotations

import logging

import stripe

from app.config import settings
from app.services.pricing import (
    BOOSTER_PRICE_CENTS,
    STRIPE_PRO_ANNUAL_PRICE_ID,
    STRIPE_PRO_MONTHLY_PRICE_ID,
)

logger = logging.getLogger(__name__)

stripe.api_key = settings.stripe_secret_key


async def create_checkout_session(
    user_id: str,
    email: str,
    tier: str,
    success_url: str = "https://talq.app/billing/success",
    cancel_url: str = "https://talq.app/billing/cancel",
) -> str:
    """Create a Stripe Checkout session. Returns the checkout URL."""
    price_id = STRIPE_PRO_MONTHLY_PRICE_ID if tier == "pro_monthly" else STRIPE_PRO_ANNUAL_PRICE_ID

    session = stripe.checkout.Session.create(
        mode="subscription",
        customer_email=email,
        line_items=[{"price": price_id, "quantity": 1}],
        success_url=success_url,
        cancel_url=cancel_url,
        metadata={"user_id": user_id},
    )
    return session.url


async def create_booster_checkout(
    user_id: str,
    email: str,
) -> str:
    """Create a one-time payment session for a booster pack."""
    session = stripe.checkout.Session.create(
        mode="payment",
        customer_email=email,
        line_items=[
            {
                "price_data": {
                    "currency": "usd",
                    "unit_amount": BOOSTER_PRICE_CENTS,
                    "product_data": {"name": "Talq Pro Booster — 500 takes"},
                },
                "quantity": 1,
            }
        ],
        metadata={"user_id": user_id, "type": "booster"},
    )
    return session.url


def verify_webhook(payload: bytes, sig_header: str) -> dict:
    """Verify and parse a Stripe webhook event."""
    event = stripe.Webhook.construct_event(payload, sig_header, settings.stripe_webhook_secret)
    return event
