"""Characterization tests for token/text core utilities.

Locks the CURRENT behavior of `estimate_tokens_simple` (`utils/tokens.py`)
and `truncate_ellipsis` (`utils/text.py`).
"""
from __future__ import annotations

import pytest

from encre.utils.text import truncate_ellipsis
from encre.utils.tokens import estimate_tokens_simple


def test_estimate_tokens_empty_is_zero():
    assert estimate_tokens_simple("") == 0


def test_estimate_tokens_returns_nonnegative_int():
    n = estimate_tokens_simple("hello world, this is a test")
    assert isinstance(n, int)
    assert n >= 0


def test_truncate_within_limit_unchanged():
    assert truncate_ellipsis("short", 10) == "short"


def test_truncate_at_limit_unchanged():
    assert truncate_ellipsis("abcdefghij", 10) == "abcdefghij"


def test_truncate_over_limit_adds_ellipsis():
    out = truncate_ellipsis("x" * 20, 10)
    assert out.endswith("...")
    assert len(out) == 10


def test_truncate_degenerate_limit_hard_cut():
    out = truncate_ellipsis("x" * 20, 2)
    assert out == "xx"
    assert "..." not in out


def test_truncate_negative_raises():
    with pytest.raises(ValueError):
        truncate_ellipsis("x", -1)


def test_truncate_result_never_exceeds_max():
    for max_len in range(0, 12):
        out = truncate_ellipsis("y" * 30, max_len)
        assert len(out) <= max_len
