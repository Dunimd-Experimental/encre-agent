"""Characterization tests for the handler circuit breaker.

Locks the CURRENT behavior of `HandlerCircuitBreaker` in
`events/ledger.py` -- failure counting, open/close gating, success reset
and exponential cooldown backoff.
"""
from __future__ import annotations

from encre.events.ledger import HandlerCircuitBreaker


def test_fresh_breaker_allows():
    cb = HandlerCircuitBreaker(failure_threshold=3, cooldown_seconds=30.0)
    assert cb.allow("k") is True


def test_failures_below_threshold_stay_closed():
    cb = HandlerCircuitBreaker(failure_threshold=3, cooldown_seconds=30.0)
    assert cb.record_failure("k") is False
    assert cb.record_failure("k") is False
    assert cb.allow("k") is True


def test_failure_at_threshold_opens():
    cb = HandlerCircuitBreaker(failure_threshold=3, cooldown_seconds=30.0)
    cb.record_failure("k")
    cb.record_failure("k")
    assert cb.record_failure("k") is True  # opened


def test_open_breaker_gates_attempts():
    cb = HandlerCircuitBreaker(failure_threshold=1, cooldown_seconds=30.0)
    cb.record_failure("k")  # opens immediately
    assert cb.allow("k") is False


def test_record_success_resets():
    cb = HandlerCircuitBreaker(failure_threshold=1, cooldown_seconds=30.0)
    cb.record_failure("k")
    cb.record_success("k")
    assert cb.allow("k") is True
    assert cb.status("k")["failures"] == 0


def test_status_snapshot_fields():
    cb = HandlerCircuitBreaker(failure_threshold=3, cooldown_seconds=30.0)
    cb.record_failure("k")
    snap = cb.status("k")
    assert set(snap) == {"failures", "open_until", "cooldown"}
    assert snap["failures"] == 1


def test_cooldown_doubles_exponentially():
    cb = HandlerCircuitBreaker(failure_threshold=1, cooldown_seconds=10.0,
                               max_cooldown=1000.0)
    cb.record_failure("k")  # open #1
    first = cb.status("k")["cooldown"]
    cb.record_failure("k")  # open #2 (already open; cooldown was doubled)
    second = cb.status("k")["cooldown"]
    assert second == first * 2


def test_cooldown_capped_at_max():
    cb = HandlerCircuitBreaker(failure_threshold=1, cooldown_seconds=100.0,
                               max_cooldown=150.0)
    for _ in range(6):
        cb.record_failure("k")
    assert cb.status("k")["cooldown"] <= 150.0
