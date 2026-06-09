"""Manage the Godot engine binary: download, import, validate, export.

The manager automatically downloads Godot 4.3-stable from the official GitHub
release if it is not already present. No user intervention is needed.
"""

from __future__ import annotations

import os
import platform
import shutil
import stat
import subprocess
import zipfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional, Tuple

import requests

from ..config import godot_install_dir

GODOT_VERSION = "4.3-stable"
GODOT_BASE_URL = (
    f"https://github.com/godotengine/godot/releases/download/{GODOT_VERSION}"
)


@dataclass
class ExportResult:
    success: bool = False
    output_path: Optional[str] = None
    message: str = ""


class GodotManager:
    """Download, cache, and invoke the Godot editor in headless mode."""

    def __init__(self, install_dir: Optional[Path] = None) -> None:
        self._dir = install_dir or godot_install_dir()
        self._bin: Optional[Path] = None

    # ----- binary path ---------------------------------------------------

    @property
    def binary(self) -> Optional[Path]:
        """Return the Godot binary, downloading if necessary."""
        if self._bin and self._bin.exists():
            return self._bin
        self._bin = self._find_existing() or self._download()
        return self._bin

    def _find_existing(self) -> Optional[Path]:
        # Check common names
        for name in (
            "Godot_v4.3-stable_linux.x86_64",
            "godot",
            "Godot_v4.3-stable_win64.exe",
            "Godot_v4.3-stable_win64_console.exe",
        ):
            p = self._dir / name
            if p.exists():
                return p
        # System-installed
        for name in ("godot4", "godot"):
            which = shutil.which(name)
            if which:
                return Path(which)
        return None

    def _download(self) -> Optional[Path]:
        system = platform.system().lower()
        if "linux" in system:
            archive = f"Godot_v{GODOT_VERSION}_linux.x86_64.zip"
            binary_name = f"Godot_v{GODOT_VERSION}_linux.x86_64"
        elif "windows" in system or os.name == "nt":
            archive = f"Godot_v{GODOT_VERSION}_win64.exe.zip"
            binary_name = f"Godot_v{GODOT_VERSION}_win64.exe"
        else:
            return None  # unsupported

        url = f"{GODOT_BASE_URL}/{archive}"
        zip_path = self._dir / archive
        try:
            resp = requests.get(url, stream=True, timeout=600)
            resp.raise_for_status()
            with open(zip_path, "wb") as fp:
                for chunk in resp.iter_content(chunk_size=1 << 20):
                    fp.write(chunk)
            with zipfile.ZipFile(zip_path) as zf:
                zf.extractall(self._dir)
            zip_path.unlink(missing_ok=True)
            binary = self._dir / binary_name
            if binary.exists() and system == "linux":
                binary.chmod(binary.stat().st_mode | stat.S_IEXEC)
            return binary if binary.exists() else None
        except Exception:
            return None

    # ----- operations ----------------------------------------------------

    def validate(self, project_dir: Path) -> Tuple[bool, str]:
        """Run ``godot --headless --import`` and check for errors."""
        godot = self.binary
        if godot is None:
            return False, "Godot binary not available"
        try:
            proc = subprocess.run(
                [str(godot), "--headless", "--import", "--path", str(project_dir)],
                capture_output=True,
                text=True,
                timeout=60,
            )
            if proc.returncode == 0:
                return True, "Import succeeded"
            return False, proc.stderr[:500]
        except Exception as exc:
            return False, str(exc)

    def export_templates_dir(self) -> Path:
        """Return the directory where Godot looks for export templates."""
        version = "4.3.stable"
        if os.name == "nt":
            base = Path(os.environ.get("APPDATA", Path.home())) / "Godot"
        elif platform.system() == "Darwin":
            base = Path.home() / "Library" / "Application Support" / "Godot"
        else:
            base = Path(
                os.environ.get("XDG_DATA_HOME", Path.home() / ".local" / "share")
            ) / "godot"
        return base / "export_templates" / version

    def ensure_export_templates(self) -> bool:
        """Download and install the official export templates if missing.

        Returns True if templates are present afterwards. Templates are large
        (~700 MB) so this is only invoked lazily during export.
        """
        dest = self.export_templates_dir()
        # A reasonable sentinel that templates are installed.
        if (dest / "version.txt").exists() and any(dest.glob("*release*")):
            return True
        dest.mkdir(parents=True, exist_ok=True)
        archive = f"Godot_v{GODOT_VERSION}_export_templates.tpz"
        url = f"{GODOT_BASE_URL}/{archive}"
        tpz_path = self._dir / archive
        try:
            resp = requests.get(url, stream=True, timeout=1200)
            resp.raise_for_status()
            with open(tpz_path, "wb") as fp:
                for chunk in resp.iter_content(chunk_size=1 << 20):
                    fp.write(chunk)
            # The .tpz is a zip whose entries live under "templates/".
            with zipfile.ZipFile(tpz_path) as zf:
                for member in zf.namelist():
                    name = member.split("templates/", 1)[-1]
                    if not name or member.endswith("/"):
                        continue
                    target_path = dest / name
                    target_path.parent.mkdir(parents=True, exist_ok=True)
                    with zf.open(member) as src, open(target_path, "wb") as out:
                        shutil.copyfileobj(src, out)
            tpz_path.unlink(missing_ok=True)
            return (dest / "version.txt").exists()
        except Exception:
            return False

    def export(
        self,
        project_dir: Path,
        game_title: str,
        target: str = "auto",
    ) -> ExportResult:
        """Export the project to a runnable build.

        Falls back to a "playable package" (project folder + Godot binary) if
        full export with templates is not available.
        """
        godot = self.binary
        if godot is None:
            return ExportResult(message="Godot binary not available")

        # Make sure export templates are installed for a true standalone build.
        self.ensure_export_templates()

        # Determine preset
        system = platform.system().lower()
        if target == "auto":
            target = "linux" if "linux" in system else "windows"
        preset_name = "Linux" if target == "linux" else "Windows Desktop"
        ext = ".x86_64" if target == "linux" else ".exe"

        export_dir = project_dir / "export" / target
        export_dir.mkdir(parents=True, exist_ok=True)
        out_file = export_dir / f"game{ext}"

        # Attempt proper export
        try:
            proc = subprocess.run(
                [
                    str(godot),
                    "--headless",
                    "--path",
                    str(project_dir),
                    "--export-release",
                    preset_name,
                    str(out_file),
                ],
                capture_output=True,
                text=True,
                timeout=120,
            )
            if out_file.exists() and out_file.stat().st_size > 0:
                return ExportResult(True, str(out_file), "Exported successfully")
        except Exception:
            pass

        # Fallback: bundle project + binary
        return self._fallback_package(project_dir, game_title, godot)

    def _fallback_package(
        self, project_dir: Path, game_title: str, godot: Path
    ) -> ExportResult:
        bundle_dir = project_dir / "export" / "bundle"
        bundle_dir.mkdir(parents=True, exist_ok=True)
        # Copy project
        dest_proj = bundle_dir / "project"
        if dest_proj.exists():
            shutil.rmtree(dest_proj)
        shutil.copytree(project_dir, dest_proj, ignore=shutil.ignore_patterns("export"))
        # Copy Godot binary
        dest_bin = bundle_dir / godot.name
        shutil.copy2(godot, dest_bin)
        # Write launcher scripts
        (bundle_dir / "play.sh").write_text(
            f'#!/bin/bash\ncd "$(dirname "$0")"\n./{godot.name} --path project\n',
            encoding="utf-8",
        )
        (bundle_dir / "play.bat").write_text(
            f'@echo off\ncd /d "%~dp0"\n{godot.name} --path project\n',
            encoding="utf-8",
        )
        return ExportResult(True, str(bundle_dir), "Bundled with Godot binary (fallback)")
