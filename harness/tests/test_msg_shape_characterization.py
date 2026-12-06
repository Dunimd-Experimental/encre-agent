"""Characterization tests for message-shape predicates.

Locks the CURRENT behavior of `is_synthetic_user_message` in
`utils/msg_shape.py` -- the shared predicate that keeps compaction and
session index arithmetic in agreement.
"""
from __future__ import annotations

from encre.utils.msg_shape import is_synthetic_user_message


def test_plain_user_message_is_not_synthetic():
    assert is_synthetic_user_message({"role": "user", "content": "hi"}) is False


def test_empty_message_is_not_synthetic():
    assert is_synthetic_user_message({}) is False


def test_is_synthetic_flag():
    assert is_synthetic_user_message({"is_synthetic": True}) is True


def test_compact_summary_flag():
    assert is_synthetic_user_message({"is_compact_summary": True}) is True


def test_compact_active_archive_flag():
    assert is_synthetic_user_message({"is_compact_active_archive": True}) is True


def test_compact_archive_hint_flag():
    assert is_synthetic_user_message({"is_compact_archive_hint": True}) is True


def test_compact_context_flag():
    assert is_synthetic_user_message({"is_compact_context": True}) is True


def test_compact_boundary_flag():
    assert is_synthetic_user_message({"is_compact_boundary": True}) is True


def test_falsey_flags_are_not_synthetic():
    assert is_synthetic_user_message({"is_synthetic": False, "is_compact_context": 0}) is False
