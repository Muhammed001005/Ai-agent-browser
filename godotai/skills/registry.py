"""Ordered registry of the 20 agent skills."""

from __future__ import annotations

from .base import Skill
from . import library as L


# The pipeline runs in this exact order.
SKILLS: list[Skill] = [
    L.PlanGameSkill(),
    L.DesignLevelSkill(),
    L.PlayerControllerSkill(),
    L.JumpMechanicSkill(),
    L.EnemyAISkill(),
    L.CollectiblesSkill(),
    L.ScoreSystemSkill(),
    L.HUDSkill(),
    L.InputMapSkill(),
    L.PhysicsTuningSkill(),
    L.CameraSkill(),
    L.AudioSkill(),
    L.ParticlesSkill(),
    L.DifficultyBalanceSkill(),
    L.ThemeStyleSkill(),
    L.WinLoseSkill(),
    L.AssetGenSkill(),
    L.ValidateProjectSkill(),
    L.ExportBuildSkill(),
    L.PackageDeliverSkill(),
]

assert len(SKILLS) == 20, "The agent is designed around exactly 20 skills."

_BY_NAME = {s.name: s for s in SKILLS}


def get_skill(name: str) -> Skill:
    return _BY_NAME[name]


def skill_names() -> list[str]:
    return [s.name for s in SKILLS]
