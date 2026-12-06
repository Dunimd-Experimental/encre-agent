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

# Executor for the simple task layer.
#
# ``EncreTaskExecutor`` runs an ``EncreTask`` created via ``EncreTaskManager``.
# Depending on ``task_type`` it shells out to bash, delegates the prompt to
# another agent through the injected delegation entry, or interprets the
# prompt as a newline-separated list of shell commands (a mini-workflow).
# Status and results are written back through the manager.
from collections.abc import Callable
from typing import Any

from encre.task.manager import EncreTaskManager
from encre.task.types import EncreTask


class EncreTaskExecutor:
    """Runs individual ``EncreTask`` records to completion.

    The executor is a thin async dispatcher: it marks the task ``running``,
    selects an execution strategy based on ``task.task_type`` (``bash``,
    ``agent``, or ``workflow``), records the outcome, and returns the textual
    result.  ``agent`` tasks go through the host loop's ``delegate`` entry
    (the single delegation engine); the executor never builds a second agent
    path.  Unexpected exceptions are captured into the task's ``error`` field
    rather than propagated.
    """

    def __init__(self, delegate: Callable[..., Any] | None = None) -> None:
        self._manager = EncreTaskManager()
        self._delegate = delegate

    async def execute_task(self, task_id: str) -> str:
        """Execute the task identified by *task_id*.

        Returns the task's output on success or an error string on failure /
        when the task does not exist.  Side effects: updates the task's
        status/result/error via the manager.
        """
        task = self._manager.get_task(task_id)
        if task is None:
            return f"Error: Task not found: {task_id}"

        self._manager.update_task(task_id, status="running")

        try:
            if task.task_type == "bash":
                result = await self._execute_bash(task)
            elif task.task_type == "agent":
                result = await self._execute_agent(task)
            elif task.task_type == "workflow":
                result = await self._execute_workflow(task)
            else:
                result = f"Error: Unknown task type: {task.task_type}"

            self._manager.update_task(task_id, status="completed", result=result)
            return result
        except Exception as e:
            error_msg = str(e)
            self._manager.update_task(task_id, status="failed", error=error_msg)
            return f"Error: {error_msg}"

    async def _execute_bash(self, task: EncreTask) -> str:
        """Run the task prompt as a shell command via the unified spawn seam.

        Goes through ``capabilities.process.run_oneshot`` so the long-task
        contract applies: if the surrounding task is cancelled (stop, cron
        teardown), the whole child process tree is torn down instead of
        running to completion unobserved.  Captures combined stdout/stderr
        (decoded with replacement for invalid bytes) and returns it as the
        task result.  A 120s timeout bounds runaway commands.
        """
        from encre.capabilities.process import run_oneshot
        from encre.tools._encoding import decode_bytes

        shot = await run_oneshot(
            task.prompt,
            timeout=120,
            max_output=2_000_000,
        )
        output = decode_bytes(shot.stdout)
        if shot.stderr:
            output += "\n" + decode_bytes(shot.stderr)
        if shot.timed_out:
            output += "\n[timed out after 120s; process tree terminated]"
        return output

    async def _execute_agent(self, task: EncreTask) -> str:
        """Execute the task prompt through the host loop's delegation entry.

        Model overrides come from ``task.metadata`` keys ``model`` /
        ``api_key`` / ``base_url`` / ``max_tokens``.  Returns the sub-agent's
        final text.  When no delegation entry was injected the task fails
        with an explicit message instead of constructing a second agent path.
        """
        if self._delegate is None:
            return "Error: delegation is unavailable (no delegate configured)"

        metadata = task.metadata or {}
        result = await self._delegate(
            task.prompt,
            system_prompt=f"You are executing a subtask: {task.description or task.name}",
            model=str(metadata.get("model") or ""),
            api_key=str(metadata.get("api_key") or ""),
            base_url=str(metadata.get("base_url") or ""),
            max_tokens=int(metadata.get("max_tokens") or 0),
        )
        if isinstance(result, dict):
            return str(result.get("content") or "")
        return str(result)

    async def _execute_workflow(self, task: EncreTask) -> str:
        """Treat the prompt as a newline-separated shell script.

        Each non-empty line is executed as a separate bash step (via
        ``_execute_bash`` over a throwaway ``EncreTask``) and the per-step
        output is joined with separators, producing a single combined result.
        """
        steps = task.prompt.split("\n")
        results: list[str] = []
        for step in steps:
            step = step.strip()
            if not step:
                continue
            result = await self._execute_bash(
                EncreTask(
                    id="",
                    name="step",
                    description="",
                    task_type="bash",
                    prompt=step,
                )
            )
            results.append(f"$ {step}\n{result}")
        return "\n---\n".join(results)
