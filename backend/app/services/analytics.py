"""PostHog event tracking per ARCHITECTURE.md observability spec.

Key events: signup, first_take, upgrade, cap_hit, booster_purchase.
Never log PII (no emails, no transcript content, no audio URLs).
"""

from __future__ import annotations

import logging
import uuid

from app.config import settings

logger = logging.getLogger(__name__)

_posthog = None


def _get_posthog():
    global _posthog
    if _posthog is None and settings.posthog_api_key:
        import posthog

        posthog.api_key = settings.posthog_api_key
        posthog.host = settings.posthog_host
        _posthog = posthog
    return _posthog


def track(user_id: uuid.UUID, event: str, properties: dict | None = None) -> None:
    """Track an event in PostHog. No-op if PostHog is not configured."""
    ph = _get_posthog()
    if not ph:
        logger.debug("PostHog not configured, skipping event: %s", event)
        return

    ph.capture(
        distinct_id=str(user_id),
        event=event,
        properties=properties or {},
    )


def track_signup(user_id: uuid.UUID, plan: str) -> None:
    track(user_id, "signup", {"plan": plan})


def track_first_take(user_id: uuid.UUID) -> None:
    track(user_id, "first_take")


def track_take_scored(user_id: uuid.UUID, model_used: str, duration_sec: int | None) -> None:
    track(
        user_id,
        "take_scored",
        {"model_used": model_used, "duration_sec": duration_sec},
    )


def track_upgrade(user_id: uuid.UUID, from_plan: str, to_plan: str) -> None:
    track(user_id, "upgrade", {"from_plan": from_plan, "to_plan": to_plan})


def track_cap_hit(user_id: uuid.UUID, plan: str, cap_type: str) -> None:
    track(user_id, "cap_hit", {"plan": plan, "cap_type": cap_type})


def track_booster_purchase(user_id: uuid.UUID) -> None:
    track(user_id, "booster_purchase")


def track_briefing_extraction(user_id: uuid.UUID, questions_count: int) -> None:
    track(
        user_id,
        "briefing_extraction",
        {"questions_count": questions_count},
    )
