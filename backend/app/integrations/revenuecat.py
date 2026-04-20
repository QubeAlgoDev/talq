"""RevenueCat integration — mobile IAP webhook handling."""

from __future__ import annotations

import hashlib
import hmac
import logging

from app.config import settings

logger = logging.getLogger(__name__)


def verify_webhook(payload: bytes, signature: str) -> bool:
    """Verify a RevenueCat webhook signature."""
    expected = hmac.new(
        settings.revenuecat_webhook_secret.encode(),
        payload,
        hashlib.sha256,
    ).hexdigest()
    return hmac.compare_digest(expected, signature)
