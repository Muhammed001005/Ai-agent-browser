"""Base classes shared by every agent skill."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Optional

from ..core.gemini_client import GeminiClient


ProgressFn = Callable[[str], None]


@dataclass
class BuildContext:
    """Mutable state threaded through the skill pipeline."""

    request: str
    spec: dict[str, Any]
    project_dir: Path
    output_dir: Path
    gemini: Optional[GeminiClient] = None
    difficulty: str = "normal"
    target_platform: str = "auto"
    auto_export: bool = True
    logs: list[str] = field(default_factory=list)
    artifacts: dict[str, str] = field(default_factory=dict)
    _progress: Optional[ProgressFn] = None

    def log(self, message: str) -> None:
        self.logs.append(message)
        if self._progress is not None:
            self._progress(message)

    def set_progress(self, fn: Optional[ProgressFn]) -> None:
        self._progress = fn


class Skill:
    """Abstract base class for an agent skill.

    Concrete skills set :pyattr:`name` / :pyattr:`description` and implement
    :meth:`run`. ``run`` should be defensive: a single failing skill must never
    abort the whole build, so the agent wraps each call and continues.
    """

    name: str = "skill"
    description: str = ""
    category: str = "general"

    def run(self, ctx: BuildContext) -> None:  # pragma: no cover - interface
        raise NotImplementedError

    def __repr__(self) -> str:  # pragma: no cover - debug helper
        return f"<Skill {self.name}>"
