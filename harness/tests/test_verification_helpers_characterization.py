"""Characterization tests for skill verification pure helpers.

Locks the CURRENT behavior of `_yaml_scalar`, `_extract_tools_from_body`
and `_parse_aliases` in `improve/verification.py` -- the pure helpers that
parse and render skill-artifact metadata.
"""
from __future__ import annotations

from encre.improve.verification import (
    _extract_tools_from_body,
    _parse_aliases,
    _yaml_scalar,
)


def test_yaml_scalar_quotes_strings():
    assert _yaml_scalar("hello") == '"hello"'
    assert _yaml_scalar("say \"hi\"") == '"say \\"hi\\""'


def test_yaml_scalar_renders_non_strings():
    assert _yaml_scalar(42) == "42"
    assert _yaml_scalar(True) == "True"


def test_extract_tools_from_tools_section():
    body = "## Tools\n- `tool_a` (used 3 times)\n- `tool_b` (used 1 times)\n"
    assert _extract_tools_from_body(body) == ["tool_a", "tool_b"]


def test_extract_tools_ignores_other_sections():
    body = "## Notes\n- `not_a_tool` (used 2 times)\n"
    assert _extract_tools_from_body(body) == []


def test_extract_tools_dedupes():
    body = "## Tools\n- `tool_a` (used 3 times)\n- `tool_a` (used 1 times)\n"
    assert _extract_tools_from_body(body) == ["tool_a"]


def test_parse_aliases_from_list():
    assert _parse_aliases(["a", " b ", ""]) == ["a", "b"]


def test_parse_aliases_from_comma_string():
    assert _parse_aliases("a, b, c") == ["a", "b", "c"]


def test_parse_aliases_empty_returns_empty():
    assert _parse_aliases(None) == []
    assert _parse_aliases("") == []
