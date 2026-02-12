"""LLM provider and robust fallback logic for the producer platform."""

from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Optional

from openai import OpenAI


@dataclass
class LLMResult:
    """Standardized response from LLM layer."""

    text: str
    used_fallback: bool
    reason: Optional[str] = None


class LLMClient:
    """Thin wrapper around OpenAI API with graceful fallbacks."""

    def __init__(self, api_key: Optional[str] = None, model: Optional[str] = None) -> None:
        self.api_key = api_key or os.getenv("OPENAI_API_KEY", "")
        self.model = model or os.getenv("OPENAI_MODEL", "gpt-4o-mini")
        self._client = OpenAI(api_key=self.api_key) if self.api_key else None

    @property
    def available(self) -> bool:
        return self._client is not None

    def complete(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.4,
        max_tokens: int = 900,
        fallback_text: str = "Сейчас AI-модуль недоступен, но я не оставлю вас без плана."
    ) -> LLMResult:
        """Generate completion; return deterministic fallback on any failure."""
        if not self._client:
            return LLMResult(text=fallback_text, used_fallback=True, reason="missing_api_key")

        try:
            response = self._client.chat.completions.create(
                model=self.model,
                temperature=temperature,
                max_tokens=max_tokens,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
            )
            content = response.choices[0].message.content if response.choices else None
            if content:
                return LLMResult(text=content.strip(), used_fallback=False)
            return LLMResult(text=fallback_text, used_fallback=True, reason="empty_response")
        except Exception as exc:  # noqa: BLE001
            return LLMResult(text=fallback_text, used_fallback=True, reason=str(exc))
