"""Briefing document extraction — extracts likely Q&A questions from uploaded docs.

This is P0-1, the zero-competitor moat feature.
"""

from __future__ import annotations

import logging
from typing import Any

from app.integrations.ai_providers import get_ai_provider

logger = logging.getLogger(__name__)

EXTRACTION_PROMPT = """You are an expert event moderator and media trainer.

Given the following briefing document for an upcoming speaking engagement, extract the most likely questions that a moderator, interviewer, or audience member would ask.

For each question, also provide brief reference notes (key talking points the speaker should hit).

Document:
---
{document_text}
---

Return a JSON object with this exact format:
{{
  "panel_name": "<suggested panel/session name>",
  "event": "<event name if mentioned, otherwise null>",
  "questions": [
    {{
      "text": "<the question>",
      "reference": "<key talking points, as bullet points>"
    }}
  ]
}}

Extract 4-8 questions. Focus on the hardest, most probing questions — the ones the speaker would most benefit from rehearsing."""


async def extract_questions(document_text: str) -> dict[str, Any]:
    """Extract questions from a briefing document.

    Returns dict with panel_name, event, and questions list.
    """
    prompt = EXTRACTION_PROMPT.format(document_text=document_text)
    provider = get_ai_provider("claude-haiku-4-5-20251001", None)

    result = await provider.complete(prompt)

    import json

    try:
        return json.loads(result)
    except json.JSONDecodeError as exc:
        logger.error("Extraction returned invalid JSON: %s", result[:200])
        raise ValueError("Failed to parse extraction results") from exc
