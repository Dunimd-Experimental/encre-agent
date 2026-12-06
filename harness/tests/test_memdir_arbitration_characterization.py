"""Characterization tests for arbitration dedupe fingerprint.

Locks the CURRENT behavior of `_subject_fingerprint` in
`memdir/arbitration.py` -- the stable dedupe fingerprint over an
arbitration task's identity fields.
"""
from __future__ import annotations

from encre.memdir.arbitration import _subject_fingerprint


def test_fingerprint_is_deterministic():
    subj = {"entry_id": "e1", "content": "hello"}
    assert _subject_fingerprint(subj) == _subject_fingerprint(subj)


def test_fingerprint_is_16_hex_chars():
    fp = _subject_fingerprint({"entry_id": "e1"})
    assert len(fp) == 16
    assert all(c in "0123456789abcdef" for c in fp)


def test_fingerprint_ignores_irrelevant_fields():
    # Only identity fields participate; extra keys do not change the hash.
    a = _subject_fingerprint({"entry_id": "e1", "priority": 5})
    b = _subject_fingerprint({"entry_id": "e1", "priority": 99})
    assert a == b


def test_fingerprint_distinguishes_different_identity():
    a = _subject_fingerprint({"entry_id": "e1"})
    b = _subject_fingerprint({"entry_id": "e2"})
    assert a != b


def test_fingerprint_empty_subject_is_stable():
    # No identity fields -> empty identity dict -> stable fingerprint.
    assert _subject_fingerprint({}) == _subject_fingerprint({"unrelated": 1})
