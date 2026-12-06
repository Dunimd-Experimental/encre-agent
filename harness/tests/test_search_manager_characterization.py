"""Characterization tests for search-manager pure helpers.

Locks the CURRENT behavior of `_pick_search_tool`, `_truncate_content`
and `_normalize_result_entry` in `search/manager.py`.
"""
from __future__ import annotations

from encre.search.manager import (
    _normalize_result_entry,
    _pick_search_tool,
    _truncate_content,
)


def test_pick_prefers_search_named_tool():
    tools = [{"name": "fetch"}, {"name": "web_search"}, {"name": "other"}]
    assert _pick_search_tool(tools) == "web_search"


def test_pick_falls_back_to_first_tool():
    tools = [{"name": "fetch"}, {"name": "browse"}]
    assert _pick_search_tool(tools) == "fetch"


def test_pick_web_keyword_counts():
    tools = [{"name": "web_lookup"}]
    assert _pick_search_tool(tools) == "web_lookup"


def test_truncate_within_limit_unchanged():
    assert _truncate_content("short", 100) == "short"


def test_truncate_exactly_at_limit_unchanged():
    assert _truncate_content("x" * 10, 10) == "x" * 10


def test_truncate_over_limit_adds_marker():
    out = _truncate_content("x" * 50, 10)
    assert out.startswith("x" * 10)
    assert "truncated" in out


def test_normalize_maps_canonical_keys():
    entry = {"title": "T", "url": "http://x", "content": "C"}
    assert _normalize_result_entry(entry) == {
        "title": "T", "url": "http://x", "content": "C",
    }


def test_normalize_maps_alternate_keys():
    entry = {"name": "N", "link": "http://y", "snippet": "S"}
    assert _normalize_result_entry(entry) == {
        "title": "N", "url": "http://y", "content": "S",
    }


def test_normalize_empty_entry_defaults():
    assert _normalize_result_entry({}) == {
        "title": "", "url": "", "content": "",
    }
