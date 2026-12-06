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

"""The single delegation engine.

Every unit of work handed to another agent -- an isolated in-process child
loop or an external agent CLI -- goes through :class:`DelegationEngine`.  It
owns the handle registry (spawn / wait / cancel / status / active) and
normalises both mechanisms into :class:`~encre.contracts.delegation.DelegationResult`.

The mechanisms themselves are not reimplemented here:

* ``AGENT`` -> :class:`~encre.loop.sub_agent.SubAgentRunner` (isolation,
  streaming relay, transcript persistence, permission clamping).
* ``EXTERNAL_CLI`` -> :class:`~encre.delegation.bundle.SubAgentBundle`
  (argv-only spawn, minimal environment, process-tree kill).

Orchestration layers (``encre.swarm``, ``encre.dag``, ``encre.task``) sit on
top of this engine; they never spawn an agent themselves.
"""

import asyncio
import time
from typing import Any

from encre.contracts.delegation import (
    DelegationHandle,
    DelegationKind,
    DelegationRequest,
    DelegationResult,
    DelegationStatus,
)
from encre.delegation.bundle import (
    DEFAULT_MAX_OUTPUT_CHARS,
    SubAgentBundle,
)
from encre.logging_config import get_logger

logger = get_logger(__name__)

__all__ = ["DelegationEngine"]

#: Terminal handles kept for status lookups; older ones are pruned on spawn.
_MAX_RETAINED_HANDLES: int = 256

_TERMINAL_STATUSES = frozenset(
    {
        DelegationStatus.COMPLETED,
        DelegationStatus.FAILED,
        DelegationStatus.CANCELLED,
    }
)


class DelegationEngine:
    """Spawn, track and collect delegated work through two mechanisms.

    Args:
        agent_runner: The in-process mechanism (``SubAgentRunner``).  It is
            passed in by the loop wiring so the engine cannot import the
            kernel surface directly.
        session: Optional parent session, forwarded to external CLI bundles
            for workspace resolution and event publication.
        event_bus: Optional explicit bus override for external CLI events.
    """

    def __init__(
        self,
        agent_runner: Any,
        *,
        session: Any = None,
        event_bus: Any = None,
    ) -> None:
        self._agent_runner = agent_runner
        self._session = session
        self._event_bus = event_bus
        self._handles: dict[str, DelegationHandle] = {}

    # ------------------------------------------------------------------
    # DelegationPort surface
    # ------------------------------------------------------------------

    async def delegate(self, request: DelegationRequest) -> DelegationResult:
        """Run ``request`` to completion and return its normalised result."""
        return await self.wait(self.spawn(request))

    def spawn(self, request: DelegationRequest) -> DelegationHandle:
        """Start ``request`` in the background and return its handle."""
        self._prune()
        handle = DelegationHandle(
            kind=request.kind,
            status=DelegationStatus.RUNNING,
            session_id=request.session_id,
            request=request,
        )
        self._handles[handle.id] = handle
        handle.task = asyncio.create_task(self._execute(handle))
        return handle

    async def wait(self, handle: DelegationHandle) -> DelegationResult:
        """Await ``handle`` and return its result (cancellation tolerated)."""
        if handle.task is None:
            handle.status = DelegationStatus.FAILED
            return DelegationResult(
                status=DelegationStatus.FAILED,
                error="Delegation handle has no execution task",
                session_id=handle.session_id,
            )
        try:
            result = await handle.task
        except asyncio.CancelledError:
            if handle.status == DelegationStatus.CANCELLED:
                return DelegationResult(
                    status=DelegationStatus.CANCELLED,
                    cancelled=True,
                    content="[Cancelled by user]",
                    session_id=handle.session_id,
                )
            raise
        handle.status = result.status
        return result

    def cancel(self, handle: DelegationHandle) -> None:
        """Request cancellation of ``handle`` (idempotent)."""
        if handle.status in _TERMINAL_STATUSES:
            return
        handle.status = DelegationStatus.CANCELLED
        if handle.task is not None and not handle.task.done():
            handle.task.cancel()

    def status(self, handle: DelegationHandle) -> DelegationStatus:
        """Return the current lifecycle state of ``handle``."""
        return handle.status

    def active(self) -> list[DelegationHandle]:
        """Return every handle that has not reached a terminal state."""
        return [
            handle
            for handle in self._handles.values()
            if handle.status not in _TERMINAL_STATUSES
        ]

    # ------------------------------------------------------------------
    # Internal
    # ------------------------------------------------------------------

    async def _execute(self, handle: DelegationHandle) -> DelegationResult:
        """Run one handle's request through the matching mechanism."""
        request = handle.request
        if request is None:
            handle.status = DelegationStatus.FAILED
            return DelegationResult(
                status=DelegationStatus.FAILED,
                error="Delegation handle has no request",
            )
        started = time.monotonic()
        try:
            if request.kind == DelegationKind.EXTERNAL_CLI:
                result = await self._run_external_cli(request)
            else:
                result = await self._run_agent(request)
        except asyncio.CancelledError:
            handle.status = DelegationStatus.CANCELLED
            raise
        except Exception as exc:  # noqa: BLE001 - normalised into the result
            result = DelegationResult(
                status=DelegationStatus.FAILED,
                error=f"{type(exc).__name__}: {exc}",
                content=f"Error: {exc}",
                session_id=request.session_id,
            )
        result.duration_s = time.monotonic() - started
        if result.session_id is None:
            result.session_id = request.session_id
        handle.session_id = result.session_id
        handle.status = result.status
        self._request_evolution_reflect(request, result)
        return result

    def _request_evolution_reflect(
        self, request: DelegationRequest, result: DelegationResult
    ) -> None:
        """Close the delegation loop into the evolution control plane.

        A finished delegation leaves fresh memory candidates in the buffer;
        queueing a reflect duty makes the Eok governor consolidate them on
        its next tick and voice the outcome on the ``eok-main`` surface.
        The control queue is deduped and bounded, so a delegation storm
        cannot flood it; failures here must never break the delegation.
        """
        if result.status is not DelegationStatus.COMPLETED:
            return
        try:
            from encre.improve.evolution.engine import get_shared_evolution_engine

            engine = get_shared_evolution_engine()
            engine.request_reflect(
                reason=(
                    "delegation completed: "
                    f"{request.name or request.kind.value}"
                ),
                scope="buffer",
            )
        except Exception:
            logger.debug(
                "[delegation] evolution reflect request failed", exc_info=True
            )

    async def _run_agent(self, request: DelegationRequest) -> DelegationResult:
        """Run an in-process child agent through ``SubAgentRunner``."""
        if self._agent_runner is None:
            return DelegationResult(
                status=DelegationStatus.FAILED,
                error="No in-process delegation runner configured",
                content="Error: delegation is unavailable",
            )
        raw = await self._agent_runner.run(**request.agent_kwargs())
        if isinstance(raw, DelegationResult):
            return raw
        if isinstance(raw, dict):
            failed = bool(raw.get("error"))
            content = str(raw.get("content") or "")
            return DelegationResult(
                content=content,
                messages=list(raw.get("messages") or []),
                session_id=raw.get("session_id"),
                references=list(raw.get("references") or []),
                handoff=raw.get("handoff"),
                status=(
                    DelegationStatus.FAILED if failed else DelegationStatus.COMPLETED
                ),
                error=content if failed else "",
            )
        return DelegationResult(content=str(raw or ""))

    async def _run_external_cli(self, request: DelegationRequest) -> DelegationResult:
        """Run an external agent CLI through ``SubAgentBundle``."""
        bundle = SubAgentBundle(
            name=request.name or "external-agent",
            command=list(request.command),
            description="",
            timeout_s=request.timeout_s,
            cwd=request.cwd,
            env_allowlist=list(request.env_allowlist),
            session=self._session,
            bus=self._event_bus,
            max_output_chars=request.max_output_chars or DEFAULT_MAX_OUTPUT_CHARS,
        )
        content = await bundle.run(
            request.prompt,
            _session_id=request.session_id or "",
        )
        failed = content.startswith("Error:")
        return DelegationResult(
            content=content,
            session_id=request.session_id,
            status=(
                DelegationStatus.FAILED if failed else DelegationStatus.COMPLETED
            ),
            error=content if failed else "",
        )

    def _prune(self) -> None:
        """Drop the oldest terminal handles once the registry grows large."""
        if len(self._handles) <= _MAX_RETAINED_HANDLES:
            return
        terminal = sorted(
            (
                handle
                for handle in self._handles.values()
                if handle.status in _TERMINAL_STATUSES
            ),
            key=lambda handle: handle.created_at,
        )
        for handle in terminal[: len(self._handles) - _MAX_RETAINED_HANDLES]:
            self._handles.pop(handle.id, None)
