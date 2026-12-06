"""Characterization tests for swarm planner workflow-pattern detection.

Locks the CURRENT behavior of `_detect_pattern` in `swarm/planner.py` --
keyword mapping from a goal string to a known workflow pattern key.
"""
from __future__ import annotations

from encre.swarm.planner import _detect_pattern


def test_build_pattern():
    assert _detect_pattern("build a web app") == "build"


def test_debug_pattern():
    assert _detect_pattern("fix this bug") == "debug"


def test_research_pattern():
    assert _detect_pattern("research the topic") == "research"


def test_refactor_pattern():
    assert _detect_pattern("refactor the module") == "refactor"


def test_no_pattern_returns_none():
    assert _detect_pattern("hello there friend") is None


def test_pattern_case_insensitive():
    assert _detect_pattern("BUILD it now") == "build"
