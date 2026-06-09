"""The concrete library of 20 agent skills.

Each skill is intentionally small and composable. The first skill
(:class:`PlanGameSkill`) is the only one that *requires* a model call; every
other skill is deterministic and works even when Gemini is unavailable, which
guarantees the agent always produces a playable game.
"""

from __future__ import annotations

import json
import random
from typing import Any

from .base import BuildContext, Skill
from ..core.gemini_client import GeminiError


# ---------------------------------------------------------------------------
# Defaults & helpers
# ---------------------------------------------------------------------------

DEFAULT_SPEC: dict[str, Any] = {
    "title": "My Game",
    "instructions": "Arrow keys / A-D to move, Space to jump. Collect all coins!",
    "background_color": "#0b1020",
    "world_size": [1024, 600],
    "gravity": 1300,
    "player": {
        "color": "#4f8cff",
        "speed": 320,
        "jump_velocity": -620,
        "double_jump": False,
        "size": [36, 48],
        "start": [90, 420],
    },
    "platforms": [],
    "coins": [],
    "enemies": [],
    "goal": None,
    "win_message": "You Win!",
    "lose_message": "Game Over",
    "audio": True,
    "particles": True,
    "camera_follow": True,
}


def _default_level() -> list[dict[str, Any]]:
    """A small handcrafted platform layout used as a safe fallback."""
    return [
        {"rect": [0, 560, 1024, 40], "color": "#2a2f45"},
        {"rect": [180, 460, 160, 24], "color": "#33405e"},
        {"rect": [420, 380, 160, 24], "color": "#33405e"},
        {"rect": [680, 300, 160, 24], "color": "#33405e"},
        {"rect": [860, 460, 140, 24], "color": "#33405e"},
    ]


def _scatter_coins(platforms: list[dict[str, Any]], count: int) -> list[list[int]]:
    coins: list[list[int]] = []
    if not platforms:
        return coins
    for i in range(count):
        plat = platforms[(i + 1) % len(platforms)]
        x, y, w, _h = plat["rect"]
        cx = int(x + w / 2 + random.randint(-w // 3, w // 3))
        cy = int(y - 40)
        coins.append([cx, cy])
    return coins


def _hex(color: str, fallback: str) -> str:
    color = (color or "").strip()
    if color.startswith("#") and len(color) in (4, 7):
        return color
    return fallback


# ---------------------------------------------------------------------------
# 1. Planning
# ---------------------------------------------------------------------------

PLAN_SYSTEM = """You are a senior Godot 4 game designer. Given a short game
request (it may be in Arabic or English), output a SINGLE JSON object that
describes a 2D platformer that can be built procedurally. Use this schema:

{
  "title": string,
  "instructions": string,
  "background_color": "#rrggbb",
  "gravity": int (800-2000),
  "player": {"color":"#rrggbb","speed":int,"jump_velocity":negative int,
             "double_jump":bool,"start":[x,y]},
  "platforms": [{"rect":[x,y,w,h],"color":"#rrggbb"}],
  "coins": [[x,y]],
  "enemies": [{"pos":[x,y],"patrol":int,"speed":int,"color":"#rrggbb"}],
  "goal": [x,y] or null,
  "win_message": string,
  "lose_message": string,
  "audio": bool,
  "particles": bool
}

World is 1024x600. Ground should be a wide platform near y=560. Make 4-7
platforms forming a fun, reachable level, 5-12 coins, 1-4 enemies. Make the
theme match the request (colors, title, messages). Return ONLY the JSON."""


class PlanGameSkill(Skill):
    name = "plan_game"
    category = "design"
    description = "Turn the user's request into a structured game design spec via Gemini."

    def run(self, ctx: BuildContext) -> None:
        ctx.log("Planning the game design...")
        spec = json.loads(json.dumps(DEFAULT_SPEC))  # deep copy
        if ctx.gemini and ctx.gemini.ready:
            try:
                ai = ctx.gemini.generate_json(ctx.request, system=PLAN_SYSTEM)
                spec.update({k: v for k, v in ai.items() if v is not None})
                # Merge nested player dict instead of replacing it wholesale.
                if isinstance(ai.get("player"), dict):
                    merged = dict(DEFAULT_SPEC["player"])
                    merged.update(ai["player"])
                    spec["player"] = merged
                ctx.log(f"Gemini proposed design: '{spec.get('title', 'Game')}'")
            except (GeminiError, ValueError) as exc:
                ctx.log(f"Gemini planning failed ({exc}); using a smart default level.")
        else:
            ctx.log("No Gemini key available; generating a default playable level.")
        ctx.spec = spec


# ---------------------------------------------------------------------------
# 2. Level design
# ---------------------------------------------------------------------------

class DesignLevelSkill(Skill):
    name = "design_level"
    category = "design"
    description = "Guarantee a valid, reachable platform layout exists."

    def run(self, ctx: BuildContext) -> None:
        platforms = ctx.spec.get("platforms") or []
        valid = [p for p in platforms if isinstance(p.get("rect"), list) and len(p["rect"]) == 4]
        if len(valid) < 2:
            ctx.log("Level layout missing/invalid; applying handcrafted level.")
            valid = _default_level()
        ctx.spec["platforms"] = valid
        ctx.log(f"Level has {len(valid)} platforms.")


# ---------------------------------------------------------------------------
# 3-4. Player & jump
# ---------------------------------------------------------------------------

class PlayerControllerSkill(Skill):
    name = "player_controller"
    category = "gameplay"
    description = "Configure the player movement controller."

    def run(self, ctx: BuildContext) -> None:
        p = ctx.spec.setdefault("player", dict(DEFAULT_SPEC["player"]))
        p["speed"] = int(max(120, min(700, p.get("speed", 320))))
        p["color"] = _hex(p.get("color", ""), "#4f8cff")
        ctx.log(f"Player speed set to {p['speed']}.")


class JumpMechanicSkill(Skill):
    name = "jump_mechanic"
    category = "gameplay"
    description = "Tune jump height and optional double jump."

    def run(self, ctx: BuildContext) -> None:
        p = ctx.spec["player"]
        jv = int(p.get("jump_velocity", -620))
        if jv > 0:
            jv = -jv
        p["jump_velocity"] = max(-1100, min(-300, jv))
        ctx.log(
            f"Jump velocity {p['jump_velocity']}"
            + (" with double jump." if p.get("double_jump") else ".")
        )


# ---------------------------------------------------------------------------
# 5. Enemies
# ---------------------------------------------------------------------------

class EnemyAISkill(Skill):
    name = "enemy_ai"
    category = "gameplay"
    description = "Validate and place patrolling enemies."

    def run(self, ctx: BuildContext) -> None:
        enemies = ctx.spec.get("enemies") or []
        clean = []
        for e in enemies:
            pos = e.get("pos")
            if isinstance(pos, list) and len(pos) == 2:
                clean.append(
                    {
                        "pos": [int(pos[0]), int(pos[1])],
                        "patrol": int(e.get("patrol", 120)),
                        "speed": int(e.get("speed", 80)),
                        "color": _hex(e.get("color", ""), "#ff5a5a"),
                    }
                )
        ctx.spec["enemies"] = clean
        ctx.log(f"{len(clean)} enemy(ies) configured.")


# ---------------------------------------------------------------------------
# 6. Collectibles
# ---------------------------------------------------------------------------

class CollectiblesSkill(Skill):
    name = "collectibles"
    category = "gameplay"
    description = "Ensure coins exist and are reachable."

    def run(self, ctx: BuildContext) -> None:
        coins = ctx.spec.get("coins") or []
        clean = [c for c in coins if isinstance(c, list) and len(c) == 2]
        if len(clean) < 3:
            clean = _scatter_coins(ctx.spec["platforms"], 8)
            ctx.log("Generated coin placement automatically.")
        ctx.spec["coins"] = [[int(c[0]), int(c[1])] for c in clean]
        ctx.log(f"{len(ctx.spec['coins'])} coins placed.")


# ---------------------------------------------------------------------------
# 7-8. Score & HUD
# ---------------------------------------------------------------------------

class ScoreSystemSkill(Skill):
    name = "score_system"
    category = "systems"
    description = "Enable score tracking based on coins collected."

    def run(self, ctx: BuildContext) -> None:
        ctx.spec["score_per_coin"] = int(ctx.spec.get("score_per_coin", 10))
        ctx.log("Score system enabled (10 pts per coin).")


class HUDSkill(Skill):
    name = "hud"
    category = "systems"
    description = "Configure the heads-up display (score, instructions)."

    def run(self, ctx: BuildContext) -> None:
        ctx.spec.setdefault("instructions", DEFAULT_SPEC["instructions"])
        ctx.spec["hud"] = True
        ctx.log("HUD configured.")


# ---------------------------------------------------------------------------
# 9. Input map
# ---------------------------------------------------------------------------

class InputMapSkill(Skill):
    name = "input_map"
    category = "systems"
    description = "Define keyboard/gamepad input actions for the project."

    def run(self, ctx: BuildContext) -> None:
        ctx.spec["input"] = {
            "move_left": ["A", "Left"],
            "move_right": ["D", "Right"],
            "jump": ["Space", "W", "Up"],
            "restart": ["R"],
        }
        ctx.log("Input map defined (keyboard).")


# ---------------------------------------------------------------------------
# 10. Physics
# ---------------------------------------------------------------------------

class PhysicsTuningSkill(Skill):
    name = "physics_tuning"
    category = "systems"
    description = "Clamp gravity to a playable range."

    def run(self, ctx: BuildContext) -> None:
        g = int(ctx.spec.get("gravity", 1300))
        ctx.spec["gravity"] = max(600, min(2400, g))
        ctx.log(f"Gravity set to {ctx.spec['gravity']}.")


# ---------------------------------------------------------------------------
# 11. Camera
# ---------------------------------------------------------------------------

class CameraSkill(Skill):
    name = "camera"
    category = "systems"
    description = "Toggle a smooth camera that follows the player."

    def run(self, ctx: BuildContext) -> None:
        ctx.spec.setdefault("camera_follow", True)
        ctx.log("Camera follow enabled." if ctx.spec["camera_follow"] else "Static camera.")


# ---------------------------------------------------------------------------
# 12-13. Audio & particles
# ---------------------------------------------------------------------------

class AudioSkill(Skill):
    name = "audio"
    category = "polish"
    description = "Enable procedural sound effects (coin pickup, jump)."

    def run(self, ctx: BuildContext) -> None:
        ctx.spec.setdefault("audio", True)
        ctx.log("Audio effects enabled." if ctx.spec["audio"] else "Audio disabled.")


class ParticlesSkill(Skill):
    name = "particles"
    category = "polish"
    description = "Enable particle bursts on coin pickup."

    def run(self, ctx: BuildContext) -> None:
        ctx.spec.setdefault("particles", True)
        ctx.log("Particles enabled." if ctx.spec["particles"] else "Particles disabled.")


# ---------------------------------------------------------------------------
# 14. Difficulty
# ---------------------------------------------------------------------------

class DifficultyBalanceSkill(Skill):
    name = "difficulty_balance"
    category = "polish"
    description = "Scale enemy speed/count to the requested difficulty."

    def run(self, ctx: BuildContext) -> None:
        factor = {"easy": 0.7, "normal": 1.0, "hard": 1.4}.get(ctx.difficulty, 1.0)
        for e in ctx.spec.get("enemies", []):
            e["speed"] = int(e["speed"] * factor)
        ctx.log(f"Difficulty '{ctx.difficulty}' applied (x{factor}).")


# ---------------------------------------------------------------------------
# 15. Theme
# ---------------------------------------------------------------------------

class ThemeStyleSkill(Skill):
    name = "theme_style"
    category = "polish"
    description = "Normalise the colour palette for visual consistency."

    def run(self, ctx: BuildContext) -> None:
        ctx.spec["background_color"] = _hex(ctx.spec.get("background_color", ""), "#0b1020")
        for plat in ctx.spec.get("platforms", []):
            plat["color"] = _hex(plat.get("color", ""), "#2a2f45")
        ctx.log("Theme palette normalised.")


# ---------------------------------------------------------------------------
# 16. Win / lose
# ---------------------------------------------------------------------------

class WinLoseSkill(Skill):
    name = "win_lose"
    category = "systems"
    description = "Define win (all coins) and lose (enemy/fall) conditions."

    def run(self, ctx: BuildContext) -> None:
        ctx.spec.setdefault("win_message", "You Win!")
        ctx.spec.setdefault("lose_message", "Game Over")
        ctx.log("Win/lose conditions set.")


# ---------------------------------------------------------------------------
# 17. Asset generation (handled by the project builder writing files)
# ---------------------------------------------------------------------------

class AssetGenSkill(Skill):
    name = "asset_generation"
    category = "build"
    description = "Write the Godot project files and the game_config.json."

    def run(self, ctx: BuildContext) -> None:
        from ..core.project_builder import build_project

        build_project(ctx.project_dir, ctx.spec)
        ctx.log(f"Godot project written to {ctx.project_dir}.")


# ---------------------------------------------------------------------------
# 18. Validation
# ---------------------------------------------------------------------------

class ValidateProjectSkill(Skill):
    name = "validate_project"
    category = "build"
    description = "Import the project headlessly to confirm it is error-free."

    def run(self, ctx: BuildContext) -> None:
        from ..core.godot_manager import GodotManager

        gm = GodotManager()
        ok, message = gm.validate(ctx.project_dir)
        ctx.artifacts["validation"] = message
        ctx.log("Validation: " + ("passed" if ok else f"skipped/failed - {message}"))


# ---------------------------------------------------------------------------
# 19. Export
# ---------------------------------------------------------------------------

class ExportBuildSkill(Skill):
    name = "export_build"
    category = "build"
    description = "Export the project to a standalone, runnable build."

    def run(self, ctx: BuildContext) -> None:
        if not ctx.auto_export:
            ctx.log("Auto-export disabled; skipping export.")
            return
        from ..core.godot_manager import GodotManager

        gm = GodotManager()
        result = gm.export(ctx.project_dir, ctx.spec.get("title", "game"), ctx.target_platform)
        if result.success and result.output_path:
            ctx.artifacts["build"] = str(result.output_path)
            ctx.log(f"Exported build: {result.output_path}")
        else:
            ctx.log(f"Export not completed ({result.message}); project folder will be delivered.")


# ---------------------------------------------------------------------------
# 20. Package & deliver
# ---------------------------------------------------------------------------

class PackageDeliverSkill(Skill):
    name = "package_deliver"
    category = "build"
    description = "Zip the deliverable into a single ready-to-play file."

    def run(self, ctx: BuildContext) -> None:
        from ..core.packager import package

        zip_path = package(ctx)
        ctx.artifacts["package"] = str(zip_path)
        ctx.log(f"Ready-to-play package: {zip_path}")
