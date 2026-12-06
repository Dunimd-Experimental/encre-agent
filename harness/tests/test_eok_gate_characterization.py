"""Characterization + unit tests for the Eok A-class restraint path.

Locks the CURRENT behavior of improve/eok/gate.py (the EokGate restraint
math: quiet hours, daily budget, min-gap, and the A-class idle-gate
exemption) and improve/eok/bus.py (autonomy_run -> evidence report -> gated
surface emit).
"""

from __future__ import annotations

from types import SimpleNamespace

import encre.improve.eok.bus as bus_mod
import encre.improve.eok.gate as gate_mod
from encre.improve.eok.bus import (
    EokTriggerBus,
    build_memory_followup_report,
    build_task_progress_report,
    build_uncertainty_check_report,
)
from encre.improve.eok.gate import EokGate


def _cfg(monkeypatch, overrides: dict):
    """Force the gate's hot config to a controlled dict (no disk read)."""
    monkeypatch.setattr(gate_mod, "_hot_config", lambda: dict(overrides))


def _quiet(monkeypatch, in_quiet: bool):
    """Force the quiet-hours signal so tests are timezone-independent."""
    monkeypatch.setattr(gate_mod, "_in_quiet_hours", lambda *_a, **_k: in_quiet)


def test_task_progress_allowed_by_default(monkeypatch):
    _cfg(monkeypatch, {})
    _quiet(monkeypatch, False)
    assert EokGate().allow("task_progress", now=1000.0) is True


def test_master_switch_off_blocks(monkeypatch):
    _cfg(monkeypatch, {"eok_enabled": False})
    _quiet(monkeypatch, False)
    assert EokGate().allow("task_progress", now=1000.0) is False


def test_quiet_hours_block(monkeypatch):
    _cfg(monkeypatch, {})
    _quiet(monkeypatch, True)
    assert EokGate().allow("task_progress", now=1000.0) is False


def test_daily_budget_exhausted(monkeypatch):
    _cfg(monkeypatch, {"eok_daily_budget": 1, "eok_min_gap_seconds": 0})
    _quiet(monkeypatch, False)
    gate = EokGate()
    gate.record(now=1000.0)
    # Window cap 1 already charged -> the next message is refused.
    assert gate.allow("task_progress", now=1001.0) is False


def test_min_gap_too_soon_then_ok(monkeypatch):
    _cfg(monkeypatch, {"eok_min_gap_seconds": 900, "eok_daily_budget": 100})
    _quiet(monkeypatch, False)
    gate = EokGate()
    gate.record(now=1000.0)
    assert gate.allow("task_progress", now=1100.0) is False  # 100s < 900s
    assert gate.allow("task_progress", now=2000.0) is True  # 1000s >= 900s


def test_a_class_skips_idle_gate(monkeypatch):
    _cfg(monkeypatch, {})
    _quiet(monkeypatch, False)
    # Simulate "the user is active (not idle)".
    monkeypatch.setattr(EokGate, "_user_idle", lambda _self: False)
    gate = EokGate()
    # A-class (task_progress) is a awaited result: still allowed.
    assert gate.allow("task_progress", now=1000.0) is True
    # A non-exempt (B/C-class) report is gated on idle and thus refused.
    assert gate.allow("memory_report", now=1000.0) is False


def test_build_report_shape():
    event = SimpleNamespace(
        payload={
            "kind": "commitment",
            "reason": "due promise: summarize the report",
            "max_turns": 8,
            "session_id": "autonomy-abc",
        }
    )
    report = build_task_progress_report(event)
    assert report is not None
    assert report["session_id"] == "eok-main"
    assert report["kind"] == "task_progress"
    assert "due promise: summarize the report" in report["text"]
    assert report["evidence"]["autonomy_session_id"] == "autonomy-abc"
    assert report["evidence"]["source"] == "autonomy_run"
    assert "ts" in report


def test_build_report_drops_empty():
    # Nothing reportable -> None (never an empty-recall ping).
    event = SimpleNamespace(payload={"kind": "", "reason": "", "session_id": ""})
    assert build_task_progress_report(event) is None
    # Malformed payload -> None.
    assert build_task_progress_report(SimpleNamespace(payload=None)) is None


def test_bus_emits_when_allowed(monkeypatch):
    _cfg(monkeypatch, {})
    _quiet(monkeypatch, False)
    sent: list[dict] = []
    monkeypatch.setattr(bus_mod, "emit_eok", lambda payload: sent.append(payload) or True)
    bus = EokTriggerBus()
    event = SimpleNamespace(
        kind="autonomy_run",
        payload={"kind": "commitment", "reason": "r", "max_turns": 4, "session_id": "s"},
    )
    bus._on_event("autonomy_run", event)
    assert len(sent) == 1
    assert sent[0]["kind"] == "task_progress"


def test_bus_ignores_other_kinds(monkeypatch):
    _cfg(monkeypatch, {})
    _quiet(monkeypatch, False)
    sent: list[dict] = []
    monkeypatch.setattr(bus_mod, "emit_eok", lambda payload: sent.append(payload) or True)
    bus = EokTriggerBus()
    bus._on_event("memory_candidate", SimpleNamespace(payload={}))
    assert sent == []


def test_bus_records_only_on_emit(monkeypatch):
    _cfg(monkeypatch, {"eok_min_gap_seconds": 900})
    _quiet(monkeypatch, False)
    # emit fails -> budget/min-gap must NOT be charged.
    monkeypatch.setattr(bus_mod, "emit_eok", lambda _payload: False)
    bus = EokTriggerBus()
    event = SimpleNamespace(
        kind="autonomy_run",
        payload={"kind": "commitment", "reason": "r", "max_turns": 4, "session_id": "s"},
    )
    bus._on_event("autonomy_run", event)
    # First emit failed, so the gate was not charged: a retry still allowed.
    monkeypatch.setattr(bus_mod, "emit_eok", lambda _payload: True)
    bus._on_event("autonomy_run", event)
    sent_again: list[dict] = []
    monkeypatch.setattr(bus_mod, "emit_eok", lambda p: sent_again.append(p) or True)
    # Within min-gap this is now refused (charged by the successful emit).
    assert bus._on_event("autonomy_run", event) is None
    assert sent_again == []


# ── B-class: memory-driven follow-up ─────────────────────────────────────────


def test_memory_followup_builder_shape():
    entry = SimpleNamespace(
        content="summarize the weekly report",
        metadata={"deadline_ts": 1700000000.0},
        id="c-1",
    )
    report = build_memory_followup_report(entry, stage=1)
    assert report is not None
    assert report["session_id"] == "eok-main"
    assert report["kind"] == "memory_followup"
    assert "summarize the weekly report" in report["text"]
    assert report["evidence"]["source"] == "due_commitment"
    assert report["evidence"]["notify_stage"] == 1
    assert "ts" in report


def test_memory_followup_builder_drops_empty():
    entry = SimpleNamespace(content="", metadata={}, id="c-2")
    assert build_memory_followup_report(entry, stage=0) is None


def test_memory_followup_routed_and_idle_gated(monkeypatch):
    _cfg(monkeypatch, {})
    _quiet(monkeypatch, False)
    entry = SimpleNamespace(content="a promise", metadata={}, id="c-3")
    report = build_memory_followup_report(entry, stage=0)
    assert report is not None
    sent: list[dict] = []
    monkeypatch.setattr(bus_mod, "emit_eok", lambda p: sent.append(p) or True)
    bus = EokTriggerBus()
    # User is idle -> the B-class report is admitted.
    monkeypatch.setattr(EokGate, "_user_idle", lambda _self: True)
    bus._emit_gated(report, "memory_followup")
    assert len(sent) == 1
    assert sent[0]["kind"] == "memory_followup"
    # User active -> idle gate refuses it.
    monkeypatch.setattr(EokGate, "_user_idle", lambda _self: False)
    bus2 = EokTriggerBus()
    bus2._emit_gated(report, "memory_followup")
    assert len(sent) == 1  # unchanged


# ── uncertainty check (self-evolution asks the user) ─────────────────────────


def test_uncertainty_builder_low_confidence_destructive():
    event = SimpleNamespace(
        payload={
            "task_id": "t-1",
            "kind": "preference",
            "action": "discard",
            "confidence": 0.2,
            "reason": "looks stale",
        }
    )
    report = build_uncertainty_check_report(event)
    assert report is not None
    assert report["session_id"] == "eok-main"
    assert report["kind"] == "uncertainty_check"
    assert report["evidence"]["action"] == "discard"
    assert report["evidence"]["confidence"] == 0.2


def test_uncertainty_builder_drops_non_uncertain():
    # Destructive but high-confidence -> not uncertainty.
    hi = SimpleNamespace(
        payload={"task_id": "t", "kind": "k", "action": "discard", "confidence": 0.9, "reason": "r"}
    )
    assert build_uncertainty_check_report(hi) is None
    # Low-confidence but non-destructive (keep/promote) -> not uncertainty.
    keep = SimpleNamespace(
        payload={"task_id": "t", "kind": "k", "action": "keep", "confidence": 0.1, "reason": "r"}
    )
    assert build_uncertainty_check_report(keep) is None


def test_uncertainty_builder_malformed_dropped():
    assert build_uncertainty_check_report(SimpleNamespace(payload=None)) is None


def test_bus_routes_arbitration_to_uncertainty(monkeypatch):
    _cfg(monkeypatch, {})
    _quiet(monkeypatch, False)
    sent: list[dict] = []
    monkeypatch.setattr(bus_mod, "emit_eok", lambda p: sent.append(p) or True)
    # uncertainty_check is idle-gated: only admitted while the user is idle.
    monkeypatch.setattr(EokGate, "_user_idle", lambda _self: True)
    bus = EokTriggerBus()
    event = SimpleNamespace(
        kind="arbitration_verdict",
        payload={
            "task_id": "t", "kind": "k", "action": "replace",
            "confidence": 0.3, "reason": "r",
        },
    )
    bus._on_event("arbitration_verdict", event)
    assert len(sent) == 1
    assert sent[0]["kind"] == "uncertainty_check"
