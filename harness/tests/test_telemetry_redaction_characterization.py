"""Characterization tests for telemetry cost / entropy / redaction helpers.

Locks the CURRENT behavior of `_compute_cost_usd`, `_shannon_entropy` and
`redact_text` in `telemetry/recorder.py` -- the pure helpers behind cost
tracking and secret redaction.
"""
from __future__ import annotations

from encre.telemetry.recorder import (
    _compute_cost_usd,
    _shannon_entropy,
    redact_text,
)


def test_shannon_entropy_empty_is_zero():
    assert _shannon_entropy("") == 0.0


def test_shannon_entropy_single_char_is_zero():
    assert _shannon_entropy("aaaa") == 0.0


def test_shannon_entropy_varied_is_positive():
    assert _shannon_entropy("abcdefgh") > 0.0


def test_compute_cost_empty_model_is_zero():
    assert _compute_cost_usd("", 1000, 1000) == 0.0


def test_compute_cost_unknown_model_is_zero():
    assert _compute_cost_usd("totally-unknown-xyz", 1000, 1000) == 0.0


def test_compute_cost_zero_tokens_is_zero():
    assert _compute_cost_usd("claude-sonnet-4", 0, 0) == 0.0


def test_redact_empty_text():
    assert redact_text("") == ("", 0)


def test_redact_aws_access_key():
    out, count = redact_text("AKIAIOSFODNN7EXAMPLE")
    assert "<redacted>" in out
    assert count == 1


def test_redact_no_secret_unchanged():
    assert redact_text("no secrets here") == ("no secrets here", 0)


def test_redact_aws_key_embedded():
    out, _ = redact_text("using key AKIAIOSFODNN7EXAMPLE now")
    assert "AKIAIOSFODNN7EXAMPLE" not in out
    assert "<redacted>" in out
