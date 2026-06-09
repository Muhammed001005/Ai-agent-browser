"""Thin wrapper around the official ``google-genai`` SDK.

The wrapper centralises model selection, error handling and JSON extraction so
that the rest of the application never talks to the SDK directly. It degrades
gracefully: if the SDK or a valid API key is missing, calls raise
``GeminiError`` with a clear message instead of crashing the UI thread.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from typing import Iterator, Optional


class GeminiError(RuntimeError):
    """Raised when a Gemini request cannot be completed."""


@dataclass
class GeminiClient:
    api_key: str
    model: str = "gemini-2.5-flash"
    temperature: float = 0.7

    def __post_init__(self) -> None:
        self._client = None
        if self.api_key:
            try:
                from google import genai  # noqa: WPS433 (local import by design)

                self._client = genai.Client(api_key=self.api_key)
            except Exception as exc:  # pragma: no cover - depends on env
                raise GeminiError(f"Failed to initialise Gemini client: {exc}") from exc

    # ------------------------------------------------------------------
    @property
    def ready(self) -> bool:
        return self._client is not None

    def _ensure(self) -> None:
        if not self.api_key:
            raise GeminiError(
                "No Gemini API key configured. Open Settings and paste your key "
                "from https://aistudio.google.com/app/apikey"
            )
        if self._client is None:
            raise GeminiError("Gemini client is not initialised.")

    # ------------------------------------------------------------------
    def generate(self, prompt: str, system: Optional[str] = None) -> str:
        """Return the full text response for a single prompt."""
        self._ensure()
        from google.genai import types  # noqa: WPS433

        config = types.GenerateContentConfig(
            temperature=self.temperature,
            system_instruction=system,
        )
        try:
            resp = self._client.models.generate_content(  # type: ignore[union-attr]
                model=self.model,
                contents=prompt,
                config=config,
            )
        except Exception as exc:  # pragma: no cover - network dependent
            raise GeminiError(str(exc)) from exc
        return (resp.text or "").strip()

    def stream(self, prompt: str, system: Optional[str] = None) -> Iterator[str]:
        """Yield response chunks for a single prompt."""
        self._ensure()
        from google.genai import types  # noqa: WPS433

        config = types.GenerateContentConfig(
            temperature=self.temperature,
            system_instruction=system,
        )
        try:
            stream = self._client.models.generate_content_stream(  # type: ignore[union-attr]
                model=self.model,
                contents=prompt,
                config=config,
            )
            for chunk in stream:
                if chunk.text:
                    yield chunk.text
        except Exception as exc:  # pragma: no cover - network dependent
            raise GeminiError(str(exc)) from exc

    def generate_json(self, prompt: str, system: Optional[str] = None) -> dict:
        """Generate content and parse the first JSON object found in it."""
        raw = self.generate(prompt, system=system)
        return extract_json(raw)


def extract_json(text: str) -> dict:
    """Best-effort extraction of a JSON object from an LLM response."""
    text = text.strip()
    # Strip markdown code fences if present.
    fence = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", text, re.DOTALL)
    if fence:
        text = fence.group(1)
    # Fall back to the outermost braces.
    if not text.startswith("{"):
        start = text.find("{")
        end = text.rfind("}")
        if start != -1 and end != -1 and end > start:
            text = text[start : end + 1]
    try:
        return json.loads(text)
    except json.JSONDecodeError as exc:
        raise GeminiError(f"Model did not return valid JSON: {exc}") from exc
