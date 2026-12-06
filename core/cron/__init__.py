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

"""Public adapter for the Encre Agent cron scheduler.

This package is the Python-facing shim for the cron scheduler implemented
in Encre Agent Core (the Rust engine). Code that wants to schedule one-shot
or recurring jobs goes through :func:`resolve_cron_scheduler`, which lazily
imports and returns the concrete ``EncreScheduler`` from the harness
distribution; all job model, persistence, and dispatch logic lives in that
class.

The construction is intentionally indirect: callers never import
``EncreScheduler`` at module load time, so importing this package stays
cheap and does not pull the harness into memory for callers that only need
the scheduler handle. It also gives the harness a single point to
substitute a different implementation (for example a no-op stub during
tests) without touching downstream call sites.

Typical usage::

    from encre.cron import resolve_cron_scheduler

    scheduler = resolve_cron_scheduler()
    # scheduler.create_job(...) / scheduler.list_jobs() / ...
"""

from .scheduler_provider import resolve_cron_scheduler

__all__ = [
    "resolve_cron_scheduler",
]
