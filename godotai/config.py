"""Application configuration and persistent settings.

Settings (including the user-provided Gemini API key) are stored in a JSON
file inside the user's home directory so they survive across restarts. The
API key can also be supplied through the ``GEMINI_API_KEY`` environment
variable, which takes precedence when present.
"""

from __future__ import annotations

import json
import os
from dataclasses import dataclass, asdict, field
from pathlib import Path
from typing import Any


APP_DIR_NAME = ".godot_ai_builder"


def app_data_dir() -> Path:
    """Return (and create) the per-user application data directory."""
    base = Path.home() / APP_DIR_NAME
    base.mkdir(parents=True, exist_ok=True)
    return base


def default_output_dir() -> Path:
    out = app_data_dir() / "games"
    out.mkdir(parents=True, exist_ok=True)
    return out


def godot_install_dir() -> Path:
    d = app_data_dir() / "engine"
    d.mkdir(parents=True, exist_ok=True)
    return d


@dataclass
class Settings:
    """User-configurable settings persisted to disk."""

    api_key: str = ""
    model: str = "gemini-2.5-flash"
    output_dir: str = field(default_factory=lambda: str(default_output_dir()))
    auto_export: bool = True
    export_platform: str = "auto"  # auto | windows | linux | web
    temperature: float = 0.7
    theme: str = "dark"

    # ----- persistence ---------------------------------------------------
    @classmethod
    def path(cls) -> Path:
        return app_data_dir() / "settings.json"

    @classmethod
    def load(cls) -> "Settings":
        p = cls.path()
        data: dict[str, Any] = {}
        if p.exists():
            try:
                data = json.loads(p.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, OSError):
                data = {}
        settings = cls(**{k: v for k, v in data.items() if k in cls.__annotations__})
        # Environment variable always wins for the API key.
        env_key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
        if env_key:
            settings.api_key = env_key
        return settings

    def save(self) -> None:
        self.path().write_text(
            json.dumps(asdict(self), indent=2, ensure_ascii=False), encoding="utf-8"
        )

    def effective_api_key(self) -> str:
        return (
            os.environ.get("GEMINI_API_KEY")
            or os.environ.get("GOOGLE_API_KEY")
            or self.api_key
            or ""
        )


# Available Gemini models exposed in the UI dropdown.
AVAILABLE_MODELS = [
    "gemini-2.5-flash",
    "gemini-2.5-pro",
    "gemini-2.0-flash",
    "gemini-1.5-flash",
    "gemini-1.5-pro",
]
