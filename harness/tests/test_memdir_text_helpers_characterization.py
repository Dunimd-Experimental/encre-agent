"""Characterization tests for memdir judgment text helpers.

Locks the CURRENT behavior of `_matches` and `_extract_content` in
`memdir/judgment.py`.
"""
from __future__ import annotations

from encre.memdir.judgment import _extract_content, _matches


def test_matches_true():
    assert _matches("hello world", (r"world",)) is True


def test_matches_false():
    assert _matches("hello there", (r"world",)) is False


def test_matches_case_insensitive():
    assert _matches("HELLO", (r"hello",)) is True


def test_matches_any_of_patterns():
    assert _matches("abcdef", (r"xyz", r"def")) is True


def test_extract_content_primary_key():
    assert _extract_content({"content": "hello"}) == "hello"


def test_extract_content_fallback_keys():
    assert _extract_content({"text": "world"}) == "world"
    assert _extract_content({"summary": "sum"}) == "sum"


def test_extract_content_prefers_earlier_key():
    assert _extract_content({"content": "first", "text": "second"}) == "first"


def test_extract_content_nested_experience():
    assert _extract_content({"experience": {"content": "deep"}}) == "deep"


def test_extract_content_empty_returns_empty():
    assert _extract_content({}) == ""
    assert _extract_content({"content": "   "}) == ""
