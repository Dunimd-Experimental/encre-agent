#!/usr/bin/env python3
# -*- coding: utf-8 -*-

# Copyright © 2025-2026 Wenze Wei. All Rights Reserved.
#
# This file is part of Encre Agent.
# The Encre Agent project belongs to the Dunimd Team.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# You may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
#
# DISCLAIMER: Users must comply with applicable AI regulations.
# Non-compliance may result in service termination or legal liability.

from __future__ import annotations

"""Dedicated tests for the session state ledger and the goal-check phase.

These cover the state-unification pass directly:

* ``StateManager`` as the single state write entry (``record`` /
  ``ledger_events`` / ``bind_loop_state`` / ``transition``) and its graceful
  degradation without a backbone;
* ``LoopStateMachine`` rebuilt from the same ``EventSourcedBus`` ledger,
  including crash recovery and the crash-mid-turn journal;
* ``PhaseGoalCheckMixin`` driven by a real :class:`EncreLoop` (only the
  provider backend is a mock -- the loop, mode manager and session writes are
  real), matching how the stop path is exercised in ``test_goal_drive.py``;
* checkpoint/rollback markers and ``replay_session`` reading that one ledger.
"""

from unittest.mock import MagicMock, patch

import pytest

from encre.config import EncreConfig
from encre.events import EventSourcedBus
from encre.loop import EncreLoop
from encre.loop.state import (
    PHASE_COMPLETED_EVENT_TYPE,
    TURN_COMPLETED_EVENT_TYPE,
    LoopState,
    LoopStateMachine,
    LoopTransitionError,
)
from encre.loop.turn_ctx import TurnContext, TurnExit
from encre.loop.turn_state.manager import StateManager
from encre.modes.goal import DONE, PENDING
from encre.replay import replay_session
from encre.session import EncreSession
from encre.utils.types import Finish

#: The live lookup of the user-configured turn budget.  Pinned to "not
#: configured" so a developer's own UI settings cannot change the stall test.
_TURN_LIMIT_LOOKUP = "encre.modes.goal._configured_turn_limit"


class _FakeSession:
    """Minimal session double: an id, metadata and an optional backbone."""

    def __init__(self, session_id: str = "sess-1") -> None:
        """Create a session with an id and empty metadata.

        Args:
            session_id: Identifier used for event ownership on the backbone.
        """
        self.id = session_id
        self.metadata: dict = {}


def _manager(tmp_path, session_id: str = "sess-1") -> tuple[_FakeSession, StateManager]:
    """Build a fake session plus a StateManager over a persistent ledger.

    Args:
        tmp_path: pytest temp directory for the ledger file.
        session_id: Session id used for event ownership.

    Returns:
        A tuple of the fake session and the StateManager bound to its backbone.
    """
    session = _FakeSession(session_id)
    session.event_bus = EventSourcedBus(
        "state", ledger_path=tmp_path / f"{session_id}.jsonl",
    )
    return session, StateManager(session)


class TestStateManagerWriteEntry:
    """StateManager is the single state write entry."""

    def test_record_publishes_to_the_ledger(self, tmp_path):
        """record must append the event and ledger_events must return it."""
        _session, mgr = _manager(tmp_path)
        event = mgr.record("state", {"from": "idle", "to": "running"})
        assert event is not None and event.kind == "state"
        assert [e.kind for e in mgr.ledger_events()] == ["state"]

    def test_record_without_backbone_degrades_to_noop(self):
        """A session with no event bus must not raise and must report no events."""
        mgr = StateManager(_FakeSession("sess-none"))
        assert mgr.record("state", {"to": "running"}) is None
        assert mgr.ledger_events() == []

    def test_ledger_survives_a_fresh_writer(self, tmp_path):
        """A new StateManager on the same file must read the earlier events."""
        path = tmp_path / "shared.jsonl"
        first = _FakeSession("sess-shared")
        first.event_bus = EventSourcedBus("state", ledger_path=path)
        StateManager(first).record("state", {"to": "running"})

        second = _FakeSession("sess-shared")
        second.event_bus = EventSourcedBus("state", ledger_path=path)
        assert [e.kind for e in StateManager(second).ledger_events()] == ["state"]

    def test_change_log_mirrors_state_changed(self, tmp_path):
        """Typed setters must still keep the local change log and the ledger in sync."""
        _session, mgr = _manager(tmp_path)
        mgr.task_stage = "plan"
        assert mgr.change_log()[-1]["new"] == "plan"
        assert "state_changed" in [e.kind for e in mgr.ledger_events()]

    def test_transition_routes_through_the_bound_machine(self, tmp_path):
        """transition must move the bound LoopStateMachine and report its state."""
        _session, mgr = _manager(tmp_path)
        machine = LoopStateMachine(mgr)
        mgr.bind_loop_state(machine)
        assert mgr.loop_state is machine
        assert mgr.transition(LoopState.RUNNING) is LoopState.RUNNING
        assert machine.state is LoopState.RUNNING

    def test_transition_swallows_an_illegal_move(self, tmp_path):
        """An illegal transition is logged and dropped, never raised, on this path."""
        _session, mgr = _manager(tmp_path)
        machine = LoopStateMachine(mgr)
        mgr.bind_loop_state(machine)
        assert mgr.transition(LoopState.WAITING_QUESTION) is None
        assert machine.state is LoopState.IDLE

    def test_transition_without_a_bound_machine_returns_none(self, tmp_path):
        """Bookkeeping before wiring must be a no-op rather than a crash."""
        _session, mgr = _manager(tmp_path)
        assert mgr.transition(LoopState.RUNNING) is None


class TestLoopStateMachineOnLedger:
    """The runtime state machine rebuilds from, and writes to, one ledger."""

    def test_state_survives_a_restart(self, tmp_path):
        """A fresh machine on the same ledger must resume the persisted state."""
        path = tmp_path / "restart.jsonl"
        first = _FakeSession("sess-restart")
        first.event_bus = EventSourcedBus("state", ledger_path=path)
        first_mgr = StateManager(first)
        machine = LoopStateMachine(first_mgr)
        first_mgr.bind_loop_state(machine)
        machine.transition(LoopState.RUNNING)
        machine.transition(LoopState.WAITING_PERMISSION)

        second = _FakeSession("sess-restart")
        second.event_bus = EventSourcedBus("state", ledger_path=path)
        rebuilt = LoopStateMachine(StateManager(second))
        assert rebuilt.state is LoopState.WAITING_PERMISSION

    def test_crash_recovery_resumes_running_and_records_it(self, tmp_path):
        """A stale waiting state must be recovered to running on the same ledger."""
        path = tmp_path / "recover.jsonl"
        session = _FakeSession("sess-recover")
        session.event_bus = EventSourcedBus("state", ledger_path=path)
        mgr = StateManager(session)
        machine = LoopStateMachine(mgr)
        mgr.bind_loop_state(machine)
        machine.transition(LoopState.RUNNING)
        machine.transition(LoopState.WAITING_REVIEW)

        recovered = machine.recover_from_crash()
        assert recovered == {"from": "waiting_review", "to": "running"}
        assert machine.state is LoopState.RUNNING
        assert "state_recovered" in [e.kind for e in mgr.ledger_events()]

    def test_last_incomplete_turn_detects_a_crash_mid_turn(self):
        """Completed phases without a turn_completed marker mean the turn died."""
        session = _FakeSession("sess-turn")
        session.event_bus = EventSourcedBus("state")
        mgr = StateManager(session)
        mgr.record(PHASE_COMPLETED_EVENT_TYPE, {"turn": 4, "phase": "model"})
        mgr.record(PHASE_COMPLETED_EVENT_TYPE, {"turn": 4, "phase": "tools"})

        machine = LoopStateMachine(mgr)
        assert machine.last_incomplete_turn() == {
            "turn": 4,
            "last_phase": "tools",
            "phases_completed": 2,
        }
        mgr.record(TURN_COMPLETED_EVENT_TYPE, {"turn": 4})
        assert LoopStateMachine(mgr).last_incomplete_turn() is None

    def test_illegal_transition_raises_on_the_direct_path(self):
        """Callers that use the machine directly get a typed error."""
        session = _FakeSession("sess-illegal")
        session.event_bus = EventSourcedBus("state")
        machine = LoopStateMachine(StateManager(session))
        with pytest.raises(LoopTransitionError):
            machine.transition(LoopState.WAITING_REVIEW)

    def test_mark_stopped_is_always_legal_and_terminal(self):
        """A terminated session is terminal even from a waiting state."""
        session = _FakeSession("sess-stop")
        session.event_bus = EventSourcedBus("state")
        machine = LoopStateMachine(StateManager(session))
        machine.transition(LoopState.RUNNING)
        assert machine.mark_stopped() is LoopState.STOPPED
        assert machine.mark_stopped() is LoopState.STOPPED


# Goal check on a real loop


def _make_loop(monkeypatch, tmp_path) -> EncreLoop:
    """Build a real EncreLoop with only the provider backend mocked.

    Args:
        monkeypatch: pytest fixture used to set the data directory.
        tmp_path: pytest temp directory under which the data directory is created.

    Returns:
        A fully constructed loop whose provider backend is a MagicMock double.
    """
    monkeypatch.setenv("ENCRE_DATA_DIR", str(tmp_path / "data"))
    config = EncreConfig(
        model="gpt-5.6",
        backend_type="openai",
        permission_mode="default",
        max_turns=10,
        max_tokens=4096,
        log_level="ERROR",
        enable_prompt_caching=False,
    )
    session = EncreSession(config)
    with patch("encre.loop.create_backend") as mock_create_backend:
        backend = MagicMock()
        backend.supports_tool_calling.return_value = True
        backend.supports_prompt_caching.return_value = False
        backend.context_window_size.return_value = 128000
        mock_create_backend.return_value = backend
        return EncreLoop(config=config, session=session)


def _activate(loop: EncreLoop, statuses: list[str], kind: str = "goal") -> None:
    """Enter ``kind`` mode and approve a review, installing the standing goal.

    Args:
        loop: Loop whose mode manager and session are configured.
        statuses: Per-plan-item statuses used to build the checklist.
        kind: Mode name entered and recorded on the approved review.
    """
    loop.set_mode(kind)
    loop.session.plan_items = [
        {"id": f"t{i}", "text": f"Item {i}", "status": status}
        for i, status in enumerate(statuses)
    ]
    loop.session.metadata["reviews"] = [{
        "review_id": "rv1",
        "mode": kind,
        "status": "review",
        "content": f"My {kind}",
        "files": [],
    }]
    loop.resolve_review("rv1", True)


def _make_turn(loop: EncreLoop, text: str = "All set.") -> TurnContext:
    """Build a TurnContext carrying a single text part for the gate to read.

    Args:
        loop: Loop whose slash-command mode selects the turn flavour.
        text: Single synthetic user text part placed on the turn.

    Returns:
        A TurnContext with ``text_parts`` set to ``[text]``.
    """
    turn = TurnContext("do the work", None, "", loop.config.slash_command_mode, None)
    turn.text_parts = [text]
    return turn


async def _gate(loop: EncreLoop, turn: TurnContext) -> tuple[list, object, bool]:
    """Run the real PhaseGoalCheckMixin and collect what it emitted.

    Args:
        loop: Loop whose ``_phase_goal_check`` is invoked.
        turn: Turn context handed to the gate.

    Returns:
        A tuple of emitted events, the active goal, and the handled flag. When
        the gate raises ``TurnExit`` the goal is reported as None and handled
        is False.
    """
    events: list = []
    try:
        goal, handled = await loop._phase_goal_check(
            turn, loop._mode_mgr, events.append,
        )
    except TurnExit:
        return events, None, False
    return events, goal, handled


def _finish_of(events: list) -> Finish | None:
    """Return the first Finish event in ``events``, or None.

    Args:
        events: Sequence of events emitted by the goal gate.

    Returns:
        The first :class:`Finish` instance found, or None if none was emitted.
    """
    return next((event for event in events if isinstance(event, Finish)), None)


def _last_system_message(loop: EncreLoop) -> str:
    """Last drive-injected message (the goal nudge or completion note).

    The goal gate delivers these as synthetic USER turns -- a mid-conversation
    ``system`` message is hoisted into the provider's system prompt, so it never
    reaches the model as a new turn.  Both carriers are accepted here.

    Args:
        loop: Loop whose session message history is searched.

    Returns:
        The content of the last matching message, or an empty string.
    """
    for message in reversed(loop.session.messages):
        role = message.get("role")
        if role == "system" or (role == "user" and message.get("is_synthetic")):
            return str(message.get("content") or "")
    return ""


class TestGoalCheckPhaseOnARealLoop:
    """The extracted goal gate drives a real loop through stop and continue."""

    async def test_remaining_items_push_the_next_turn(self, monkeypatch, tmp_path):
        """An outstanding checklist must continue the turn and name the item."""
        loop = _make_loop(monkeypatch, tmp_path)
        _activate(loop, [PENDING, PENDING])
        turn = _make_turn(loop)

        events, goal, handled = await _gate(loop, turn)

        assert handled is True
        assert goal is not None
        assert turn.do_continue is True
        assert _finish_of(events) is None
        message = _last_system_message(loop)
        assert "GOAL GOAL" in message and "Item 0" in message

    async def test_completion_stops_and_pauses_the_mode(self, monkeypatch, tmp_path):
        """A finished checklist closes the goal, pauses the drive and stops."""
        loop = _make_loop(monkeypatch, tmp_path)
        _activate(loop, [DONE, DONE])
        turn = _make_turn(loop)

        events, goal, handled = await _gate(loop, turn)

        assert handled is False and goal is None and turn.do_continue is False
        finish = _finish_of(events)
        assert finish is not None and finish.reason == "stop" and not finish.error
        assert loop.config.slash_command_mode == "goal"
        assert loop._mode_mgr.mode_paused is True
        assert loop._mode_mgr.active_goal is None
        assert loop._mode_mgr.goal_completed is True

    async def test_stall_reports_goal_incomplete(self, monkeypatch, tmp_path):
        """A spent push budget must surface a blocked finish, not end cleanly."""
        with patch(_TURN_LIMIT_LOOKUP, return_value=None):
            loop = _make_loop(monkeypatch, tmp_path)
            _activate(loop, [PENDING, PENDING])
            budget = loop._mode_mgr.active_goal.nudge_budget
            for _ in range(budget):
                assert _finish_of(await _gate(loop, _make_turn(loop))) is None
            events, _goal, _handled = await _gate(loop, _make_turn(loop))

        finish = _finish_of(events)
        assert finish is not None
        assert finish.error_code == "goal_incomplete"
        assert finish.error_category == "goal"
        assert finish.error.startswith("goal_incomplete:")
        assert loop.config.slash_command_mode == "goal"
        assert loop._mode_mgr.goal_implementing is True

    async def test_no_approved_goal_is_not_gated(self, monkeypatch, tmp_path):
        """With nothing approved the gate must return unhandled and stop normally."""
        loop = _make_loop(monkeypatch, tmp_path)
        loop.set_mode("goal")
        turn = _make_turn(loop)

        events, goal, handled = await _gate(loop, turn)

        assert goal is None and handled is False
        assert turn.do_continue is False
        assert _finish_of(events) is None
        assert "GOAL GOAL" not in _last_system_message(loop)


class TestSessionLedgerIntegration:
    """The wired loop, its checkpoints and replay share one ledger."""

    def test_loop_exposes_the_single_state_entry(self, monkeypatch, tmp_path):
        """The session's state manager and the loop's are the same object."""
        loop = _make_loop(monkeypatch, tmp_path)
        assert loop.session.state_manager is loop._state_mgr
        assert loop._state_mgr.loop_state is not None

    def test_checkpoint_rollback_marks_the_ledger(self, monkeypatch, tmp_path):
        """A rollback must append checkpoint_rolled_back to the shared ledger."""
        loop = _make_loop(monkeypatch, tmp_path)
        loop.session.add_message("user", "hello")
        checkpoint_id = loop.session.checkpoint("before-rollback")

        assert loop.session.rollback(checkpoint_id) is True
        kinds = [event.kind for event in loop._state_mgr.ledger_events()]
        assert "checkpoint_rolled_back" in kinds

    def test_replay_reads_the_same_ledger(self, monkeypatch, tmp_path):
        """replay_session must surface events written through the loop's bus."""
        loop = _make_loop(monkeypatch, tmp_path)
        loop._state_mgr.record(
            "tool_executed",
            {"tool": "file_read", "path": "a.py", "action": "read"},
        )

        result = replay_session(loop.session.id)

        assert [call["tool"] for call in result.tool_calls] == ["file_read"]
        assert result.tool_calls[0]["path"] == "a.py"
        assert result.integrity["last_seq"] >= 1

    def test_replay_reads_kernel_tool_call_events(self, monkeypatch, tmp_path):
        """Kernel ``tool_call`` payloads (tool_name) must reach replay too."""
        loop = _make_loop(monkeypatch, tmp_path)
        loop._state_mgr.record(
            "tool_call",
            {"tool_name": "bash", "success": True, "latency_ms": 12.0},
        )

        result = replay_session(loop.session.id)

        assert [call["tool"] for call in result.tool_calls] == ["bash"]
        assert result.tool_calls[0]["success"] is True
