"""AI provider abstraction — Claude, Gemini, OpenAI Whisper, and BYO keys.

Fallback chain: Claude -> Gemini Flash -> fail soft.
See docs/ARCHITECTURE.md for model routing.
"""

from __future__ import annotations

import json
import logging
import tempfile
from abc import ABC, abstractmethod
from pathlib import Path

from app.config import settings

logger = logging.getLogger(__name__)


class AIProvider(ABC):
    @abstractmethod
    async def complete(self, prompt: str) -> str:
        """Send a prompt and return the raw text response."""
        ...


class ClaudeProvider(AIProvider):
    def __init__(self, model: str, api_key: str | None = None) -> None:
        self.model = model
        self.api_key = api_key or settings.anthropic_api_key

    async def complete(self, prompt: str) -> str:
        import anthropic

        client = anthropic.AsyncAnthropic(api_key=self.api_key)
        message = await client.messages.create(
            model=self.model,
            max_tokens=2048,
            messages=[{"role": "user", "content": prompt}],
        )
        return message.content[0].text


class GeminiProvider(AIProvider):
    def __init__(self, model: str = "gemini-2.0-flash", api_key: str | None = None) -> None:
        self.model = model
        self.api_key = api_key or settings.gemini_api_key

    async def complete(self, prompt: str) -> str:
        import google.generativeai as genai

        genai.configure(api_key=self.api_key)
        model = genai.GenerativeModel(self.model)
        response = await model.generate_content_async(prompt)
        return response.text


class WhisperClient:
    def __init__(self, api_key: str | None = None) -> None:
        self.api_key = api_key or settings.openai_api_key

    async def transcribe(self, audio_path: str | Path) -> str:
        import openai

        client = openai.AsyncOpenAI(api_key=self.api_key)
        with open(audio_path, "rb") as audio_file:
            transcript = await client.audio.transcriptions.create(
                model="whisper-1",
                file=audio_file,
                response_format="text",
            )
        return transcript


def get_ai_provider(model_id: str, byo_config: str | None = None) -> AIProvider:
    """Factory: return the right AI provider for the given model."""
    if byo_config:
        config = json.loads(byo_config) if isinstance(byo_config, str) else byo_config
        preferred = config.get("preferred_model", "claude-haiku-4-5-20251001")
        if "claude" in preferred or "haiku" in preferred or "sonnet" in preferred:
            return ClaudeProvider(preferred, api_key=config.get("claude_api_key"))
        if "gemini" in preferred:
            return GeminiProvider(preferred, api_key=config.get("gemini_api_key"))

    if "claude" in model_id or "haiku" in model_id or "sonnet" in model_id:
        return ClaudeProvider(model_id)
    if "gemini" in model_id:
        return GeminiProvider(model_id)

    # Default to Claude Haiku
    return ClaudeProvider("claude-haiku-4-5-20251001")


def get_whisper_client(api_key: str | None = None) -> WhisperClient:
    return WhisperClient(api_key)
