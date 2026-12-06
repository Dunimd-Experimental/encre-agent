"""Characterization tests for Anthropic batch payload parsing.

Locks the CURRENT behavior of `_parse_anthropic_batch` in
`backends/anthropic.py`.
"""
from __future__ import annotations

from encre.backends.anthropic import _parse_anthropic_batch


def test_parse_batch_extracts_id_and_status():
    b = _parse_anthropic_batch(
        {"id": "batch_1", "processing_status": "completed"}, "anthropic"
    )
    assert b.id == "batch_1"
    assert b.status == "completed"
    assert b.provider == "anthropic"


def test_parse_batch_status_falls_back_to_status():
    b = _parse_anthropic_batch({"id": "b", "status": "in_progress"}, "p")
    assert b.status == "in_progress"


def test_parse_batch_request_counts_typed():
    b = _parse_anthropic_batch(
        {"id": "b", "request_counts": {"succeeded": 3, "failed": 1}}, "p"
    )
    assert b.request_counts == {"succeeded": 3, "failed": 1}


def test_parse_batch_metadata_excludes_known_keys():
    b = _parse_anthropic_batch(
        {"id": "b", "processing_status": "x", "custom": "val"}, "p"
    )
    assert b.metadata.get("custom") == "val"
    assert "id" not in b.metadata
    assert "processing_status" not in b.metadata
