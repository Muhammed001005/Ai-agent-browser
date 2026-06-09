"""Package the final deliverable into a ZIP archive."""

from __future__ import annotations

import shutil
from pathlib import Path

from ..skills.base import BuildContext


def package(ctx: BuildContext) -> Path:
    """Create a zip archive of the exported build or project folder.

    Returns the path to the ``.zip`` file.
    """
    title = ctx.spec.get("title", "game").replace(" ", "_")
    dest = Path(ctx.output_dir) / title
    dest.parent.mkdir(parents=True, exist_ok=True)

    # Prefer the exported build; fallback to project dir
    source = ctx.artifacts.get("build")
    if not source or not Path(source).exists():
        source = str(ctx.project_dir)

    zip_path = shutil.make_archive(str(dest), "zip", source)
    return Path(zip_path)
