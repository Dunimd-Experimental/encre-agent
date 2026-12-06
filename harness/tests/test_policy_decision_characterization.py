"""Characterization tests for the policy decision contract.

Locks the CURRENT behavior of `DecisionKind` and `PolicyDecision` in
`contracts/decisions.py` -- the auditable allow/ask/deny gate.
"""
from __future__ import annotations

import pytest

from encre.contracts.decisions import DecisionKind, PolicyDecision


def test_decision_kind_values():
    assert DecisionKind.ALLOW.value == "allow"
    assert DecisionKind.ASK.value == "ask"
    assert DecisionKind.DENY.value == "deny"


def test_allow_is_allowed():
    d = PolicyDecision.allow("safe")
    assert d.is_allowed is True
    assert d.needs_confirmation is False


def test_ask_needs_confirmation_not_allowed():
    d = PolicyDecision.ask("ambiguous")
    assert d.needs_confirmation is True
    assert d.is_allowed is False


def test_empty_reason_raises():
    with pytest.raises(ValueError):
        PolicyDecision.allow("   ")


def test_risk_out_of_range_raises():
    with pytest.raises(ValueError):
        PolicyDecision.allow("ok", risk=1.5)


def test_string_decision_coerced():
    d = PolicyDecision("allow", "ok")
    assert d.decision is DecisionKind.ALLOW


def test_fail_closed_is_deny():
    d = PolicyDecision.fail_closed("")
    assert d.decision is DecisionKind.DENY


def test_to_dict_from_dict_roundtrip():
    d = PolicyDecision.allow("ok", policy_id="p1", risk=0.2)
    restored = PolicyDecision.from_dict(d.to_dict())
    assert restored.decision is DecisionKind.ALLOW
    assert restored.reason == "ok"
    assert restored.policy_id == "p1"


def test_from_dict_unknown_defaults_deny():
    d = PolicyDecision.from_dict({"decision": "bogus", "reason": "x"})
    assert d.decision is DecisionKind.DENY
