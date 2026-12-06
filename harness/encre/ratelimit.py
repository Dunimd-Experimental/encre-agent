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

"""Tool-call rate limiting for Encre Agent.

The sliding-window state, the three nested budgets (per minute, per hour,
per day), the concurrency slots and the retry backoff all live in Encre
Agent Core's Rust engine (``native/crates/encre-core/src/ratelimit.rs``).
This module is a thin wrapper: it carries the per-instance configuration
and forwards every decision to ``encre.native``.

The only Python-side loop left is the asyncio wait used by
:meth:`EncreRateLimiter.acquire_slot`; the slot counter itself is native,
so two limiters can never disagree about how many calls are in flight.
"""

from __future__ import annotations

import asyncio
import uuid
from dataclasses import dataclass

from encre import native


@dataclass
class RateLimitResult:
    """Verdict for one tool call: allowed, when to retry, budget left."""

    allowed: bool
    retry_after: float = 0.0
    remaining: int = 0


class EncreRateLimiter:
    """Per-tool sliding-window limiter backed by the Rust engine."""

    def __init__(
        self,
        per_minute: int = 60,
        per_hour: int = 500,
        per_day: int = 5000,
        max_concurrent: int = 10,
    ) -> None:
        self.per_minute = per_minute
        self.per_hour = per_hour
        self.per_day = per_day
        self.max_concurrent = max_concurrent
        #: Native-side state key; unique per limiter instance.
        self._scope = f"ratelimit:{uuid.uuid4().hex}"

    def check(self, tool_name: str) -> RateLimitResult:
        """Record one call to *tool_name* and report the verdict."""
        allowed, retry_after, remaining = native.rate_limit_check(
            self._scope,
            tool_name,
            int(self.per_minute),
            int(self.per_hour),
            int(self.per_day),
        )
        return RateLimitResult(bool(allowed), float(retry_after), int(remaining))

    async def acquire_slot(self) -> None:
        """Wait until a concurrency slot is free, then take it."""
        while not native.rate_limit_try_slot(self._scope, int(self.max_concurrent)):
            await asyncio.sleep(0.05)

    def release_slot(self) -> None:
        """Return a concurrency slot."""
        native.rate_limit_release_slot(self._scope)

    def backoff(self, attempts: int = 0) -> float:
        """Exponential retry delay (seconds) with jitter, capped at 60."""
        return float(native.rate_limit_backoff(max(0, int(attempts))))

    def reset(self) -> None:
        """Forget every window and concurrency counter."""
        native.rate_limit_reset(self._scope)

    @property
    def active_tools(self) -> list[str]:
        """Tool names that recorded a call in the last day."""
        return list(native.rate_limit_active_tools(self._scope))


__all__ = ["EncreRateLimiter", "RateLimitResult"]
