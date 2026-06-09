"""The agent skill system.

A *skill* is a single, well-scoped capability the agent can apply while
building a game. Skills operate on a shared :class:`BuildContext` and either
mutate the evolving game specification or perform a side effect (validating,
exporting, packaging). The :data:`SKILLS` registry exposes the ordered
pipeline the agent executes.
"""

from .base import BuildContext, Skill
from .registry import SKILLS, get_skill, skill_names

__all__ = ["BuildContext", "Skill", "SKILLS", "get_skill", "skill_names"]
