"""AI scoring service — routes scoring calls through the usage ledger.

Every scoring call goes through score(). No side channels.
See docs/ARCHITECTURE.md for the fallback chain.
"""

from __future__ import annotations

import logging
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from app.integrations.ai_providers import get_ai_provider
from app.models.take import Take, TakeStatus
from app.models.usage import EventType
from app.models.user import User
from app.services import usage

logger = logging.getLogger(__name__)

SCORING_PROMPT = """You are a speaking coach scoring a recorded answer to a Q&A question.

Question: {question_text}

Transcript of the answer: {transcript}

Score the answer on four dimensions (0-100):
1. **Delivery** — pace, clarity, filler words, vocal confidence
2. **Structure** — logical flow, opening hook, clear middle, strong close
3. **Presence** — authority, engagement, conviction
4. **Recall** — accuracy against the reference material, completeness

Also provide:
- A one-paragraph feedback summary (2-3 sentences)
- 2-4 specific coaching cues as actionable next-moves (e.g., "lead with the outcome", "hold the pause at 0:32")

{reference_section}

Respond in this exact JSON format:
{{
  "scores": {{
    "delivery": <int>,
    "structure": <int>,
    "presence": <int>,
    "recall": <int>
  }},
  "feedback": "<string>",
  "coaching_cues": ["<string>", ...]
}}"""


def pick_model(user: User, prefer: str | None = None) -> tuple[str, str | None]:
    """Select scoring model based on user tier and preference."""
    if user.org and user.org.byo_keys_config:
        return ("byo", user.org.byo_keys_config)
    if prefer == "premium" and user.plan.value in ("pro", "enterprise"):
        return ("claude-sonnet-4-6", None)
    return ("claude-haiku-4-5-20251001", None)


async def score(
    db: AsyncSession,
    user: User,
    take: Take,
    question_text: str,
    reference: str | None = None,
) -> dict[str, Any]:
    """Score a take. Debits usage before calling the AI model.

    Returns dict with scores, feedback, coaching_cues, model_used, cost_usd.
    """
    # 1. Debit usage BEFORE the model call
    ledger_entry = await usage.charge(db, user, take.id, EventType.SCORING)

    # 2. Pick model
    model_id, byo_config = pick_model(user)

    # 3. Build prompt
    ref_section = ""
    if reference:
        ref_section = f"Reference material the speaker should have covered:\n{reference}"

    prompt = SCORING_PROMPT.format(
        question_text=question_text,
        transcript=take.transcript_text or "",
        reference_section=ref_section,
    )

    # 4. Call AI provider with fallback chain
    provider = get_ai_provider(model_id, byo_config)
    try:
        result = await provider.complete(prompt)
    except Exception as primary_err:
        logger.warning("Primary model %s failed: %s. Trying fallback.", model_id, primary_err)
        try:
            fallback_provider = get_ai_provider("gemini-2.0-flash", None)
            result = await fallback_provider.complete(prompt)
            model_id = "gemini-2.0-flash"
        except Exception as fallback_err:
            # Both failed — reverse the charge and fail soft
            await usage.reverse(db, ledger_entry.id)
            logger.error("All scoring models failed: %s / %s", primary_err, fallback_err)
            raise

    # 5. Parse response
    import json

    try:
        parsed = json.loads(result)
    except json.JSONDecodeError as exc:
        await usage.reverse(db, ledger_entry.id)
        raise ValueError("AI model returned invalid JSON") from exc

    # 6. Update the take
    take.scores = parsed["scores"]
    take.feedback = parsed["feedback"]
    take.coaching_cues = parsed["coaching_cues"]
    take.model_used = model_id
    take.status = TakeStatus.COMPLETED

    # 7. Update ledger with actual cost
    ledger_entry.tokens_in = (
        result.get("usage", {}).get("input_tokens", 0) if isinstance(result, dict) else 0
    )
    ledger_entry.tokens_out = (
        result.get("usage", {}).get("output_tokens", 0) if isinstance(result, dict) else 0
    )

    await db.flush()

    return {
        "scores": parsed["scores"],
        "feedback": parsed["feedback"],
        "coaching_cues": parsed["coaching_cues"],
        "model_used": model_id,
    }
