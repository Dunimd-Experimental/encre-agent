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

"""Eok: the agent's own restrained voice on the ``eok-main`` surface.

Eok is how the agent proactively reports *itself* to the user -- not a chat
reply to a request, but a self-initiated, evidence-typed message.  Three
classes, each gated by :class:`~encre.improve.eok.gate.EokGate`:

* ``task_progress`` -- a background/self-run task finished or stalled
  (idle-exempt: the user may be waiting on exactly this result).
* ``uncertainty_check`` -- self-evolution hit a low-confidence destructive
  verdict and wants the user to confirm before it lands (idle-gated).
* ``memory_followup`` -- a standing commitment came due; a nudge about the
  open loop (idle-gated).

Restraint is the whole point: every message passes quiet hours, a daily budget,
a minimum gap, and -- for the unrequested classes -- an idle gate before it may
be spoken.

The flagship facade is :class:`~encre.improve.eok.bus.EokTriggerBus`: it listens
on the shared evolution engine's surface mirror (and polls for due commitments),
builds an evidence report, gates it, and emits it onto ``eok-main`` (surfaced by
app.py's Eok listener as an ``eok_message`` broadcast).
"""

from __future__ import annotations

from encre.improve.eok.bus import (
    EOK_SESSION_ID,
    EokTriggerBus,
    build_memory_followup_report,
    build_task_progress_report,
    build_uncertainty_check_report,
    emit_eok,
    get_shared_eok_bus,
)
from encre.improve.eok.gate import EokGate
from encre.improve.eok.governor import EokGovernor, get_shared_eok_governor
from encre.improve.eok.persona import persona_brief, steward_brief

__all__ = [
    "EOK_SESSION_ID",
    "EokGate",
    "EokGovernor",
    "EokTriggerBus",
    "build_memory_followup_report",
    "build_task_progress_report",
    "build_uncertainty_check_report",
    "emit_eok",
    "get_shared_eok_bus",
    "get_shared_eok_governor",
    "persona_brief",
    "steward_brief",
]
