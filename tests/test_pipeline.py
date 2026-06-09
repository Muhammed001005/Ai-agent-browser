"""Lightweight tests that don't require a network or the Godot binary."""

from pathlib import Path

from godotai.skills import SKILLS, skill_names
from godotai.skills.library import DEFAULT_SPEC, _default_level, _scatter_coins
from godotai.core.project_builder import build_project


def test_twenty_skills():
    assert len(SKILLS) == 20
    assert len(set(skill_names())) == 20


def test_default_level_valid():
    level = _default_level()
    assert len(level) >= 4
    for plat in level:
        assert len(plat["rect"]) == 4


def test_scatter_coins():
    coins = _scatter_coins(_default_level(), 8)
    assert len(coins) == 8
    for c in coins:
        assert len(c) == 2


def test_build_project_writes_files(tmp_path: Path):
    spec = dict(DEFAULT_SPEC)
    spec["platforms"] = _default_level()
    spec["coins"] = _scatter_coins(spec["platforms"], 5)
    build_project(tmp_path, spec)
    for name in ("project.godot", "main.tscn", "Game.gd", "game_config.json", "icon.svg"):
        assert (tmp_path / name).exists(), f"missing {name}"
    # project.godot should reference the main scene
    assert "main.tscn" in (tmp_path / "project.godot").read_text()
