"""The autonomous agent that orchestrates the 20-skill pipeline.

The agent takes a natural-language game request (from the chat UI), creates a
:class:`BuildContext`, and runs every registered skill in order. Each skill is
wrapped in a try/except so that a single failure never crashes the pipeline —
the agent logs the error and continues.
"""

from __future__ import annotations

import uuid
from pathlib import Path
from typing import Callable, Optional

from .gemini_client import GeminiClient
from ..config import Settings
from ..skills import SKILLS, BuildContext


class Agent:
    """Stateful agent instance tied to one application session."""

    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self._gemini: Optional[GeminiClient] = None
        if settings.effective_api_key():
            self._gemini = GeminiClient(
                api_key=settings.effective_api_key(),
                model=settings.model,
                temperature=settings.temperature,
            )

    def refresh_gemini(self, settings: Settings) -> None:
        """Recreate the client when the user changes the key or model."""
        self.settings = settings
        if settings.effective_api_key():
            self._gemini = GeminiClient(
                api_key=settings.effective_api_key(),
                model=settings.model,
                temperature=settings.temperature,
            )
        else:
            self._gemini = None

    # ------------------------------------------------------------------

    def build_game(
        self,
        request: str,
        *,
        progress: Optional[Callable[[str], None]] = None,
        difficulty: str = "normal",
    ) -> BuildContext:
        """Run the full 20-skill pipeline and return the context."""
        run_id = uuid.uuid4().hex[:8]
        project_dir = Path(self.settings.output_dir) / f"project_{run_id}"
        project_dir.mkdir(parents=True, exist_ok=True)

        ctx = BuildContext(
            request=request,
            spec={},
            project_dir=project_dir,
            output_dir=Path(self.settings.output_dir),
            gemini=self._gemini,
            difficulty=difficulty,
            target_platform=self.settings.export_platform,
            auto_export=self.settings.auto_export,
        )
        ctx.set_progress(progress)

        ctx.log(f"[Agent] Starting pipeline (run {run_id}) — {len(SKILLS)} skills")

        for i, skill in enumerate(SKILLS, 1):
            ctx.log(f"[{i}/{len(SKILLS)}] {skill.name}: {skill.description}")
            try:
                skill.run(ctx)
            except Exception as exc:
                ctx.log(f"  ⚠  Skill '{skill.name}' failed: {exc}")

        ctx.log("[Agent] Pipeline complete.")
        return ctx
