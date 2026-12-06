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

"""Explainable idle-time memory maintenance over the existing graph APIs."""

from __future__ import annotations

import time
from typing import Any

from encre.logging_config import get_logger

logger = get_logger(__name__)

SCAN_CAP = 200
BUFFER_BACKLOG_THRESHOLD = 8
ARBITRATION_BACKLOG_THRESHOLD = 8
STALE_UNCONFIRMED_DAYS = 14.0
ORPHAN_AGE_DAYS = 7.0
MERGE_TASK_LIMIT = 3


def assess_memory_groom(
    store: Any,
    *,
    queue_pending: int = 0,
    now: float | None = None,
) -> dict[str, Any]:
    """Return measurable deficits that qualify one maintenance duty."""
    moment = time.time() if now is None else float(now)
    buffer = list(store.buffer())
    long_term = list(store.long_term())
    visible = (long_term + buffer)[:SCAN_CAP]
    duplicates = store.consolidator.find_entry_duplicates(visible)
    stale_unconfirmed = sum(
        1
        for entry in long_term
        if moment - float(getattr(entry, "created_at", 0.0) or 0.0)
        >= STALE_UNCONFIRMED_DAYS * 86400.0
        and int(getattr(getattr(entry, "decay", None), "user_confirmations", 0) or 0) == 0
    )
    orphans = sum(
        1
        for entry in long_term
        if moment - float(getattr(entry, "created_at", 0.0) or 0.0) >= ORPHAN_AGE_DAYS * 86400.0
        and not list(getattr(entry, "links", None) or [])
    )
    conflicts = sum(
        1
        for entry in visible
        for edge in list(getattr(entry, "links", None) or [])
        if str(getattr(edge, "relation", "") or "") == "contradicts"
    )
    deficits = {
        "buffer": len(buffer),
        "duplicates": len(duplicates),
        "stale_unconfirmed": stale_unconfirmed,
        "orphans": orphans,
        "conflicts": conflicts,
        "arbitration_pending": int(queue_pending),
    }
    reasons: list[str] = []
    if len(buffer) >= BUFFER_BACKLOG_THRESHOLD:
        reasons.append(f"buffer {len(buffer)} >= {BUFFER_BACKLOG_THRESHOLD}")
    if duplicates:
        reasons.append(f"duplicate pairs {len(duplicates)}")
    if stale_unconfirmed:
        reasons.append(f"stale unconfirmed {stale_unconfirmed}")
    if orphans:
        reasons.append(f"orphan nodes {orphans}")
    if int(queue_pending) >= ARBITRATION_BACKLOG_THRESHOLD:
        reasons.append(
            f"arbitration pending {int(queue_pending)} >= {ARBITRATION_BACKLOG_THRESHOLD}"
        )
    return {**deficits, "qualifies": bool(reasons), "reasons": reasons}


def enqueue_memory_groom(store: Any, queue: Any) -> dict[str, int]:
    """Run deterministic cleanup and enqueue duplicate merges for arbitration."""
    summary = {"promoted": 0, "evicted": 0, "archived": 0, "merges_queued": 0}
    try:
        consolidated = store.consolidate()
        summary["promoted"] = int(consolidated.get("promoted", 0) or 0)
        summary["evicted"] = int(consolidated.get("evicted", 0) or 0)
    except Exception:
        logger.warning("[memory-groom] buffer consolidation failed", exc_info=True)
    try:
        decayed = store.apply_decay()
        archived = decayed.get("archived", 0) or 0
        summary["archived"] = len(archived) if isinstance(archived, list) else int(archived)
    except Exception:
        logger.warning("[memory-groom] decay sweep failed", exc_info=True)

    try:
        entries = [
            entry
            for entry in store.long_term()[:SCAN_CAP]
            if not getattr(entry, "superseded_by", "") and not store.is_protected(entry)
        ]
        duplicates = store.consolidator.find_entry_duplicates(entries)
    except Exception:
        logger.warning("[memory-groom] duplicate scan failed", exc_info=True)
        return summary

    for action in duplicates[:MERGE_TASK_LIMIT]:
        members = [store.get(str(identity)) for identity in (action.file_a, action.file_b)]
        members = [entry for entry in members if entry is not None]
        if len(members) < 2:
            continue
        curate_key = f"groom:{action.file_a}:{action.file_b}"
        task = queue.enqueue_curate(
            {
                "curate_key": curate_key,
                "entries": [
                    {
                        "id": entry.id,
                        "content": entry.content,
                        "type": str(getattr(entry.type, "value", entry.type)),
                        "confidence": float(entry.confidence),
                    }
                    for entry in members
                ],
                "hint": "idle memory groom duplicate merge",
            },
            session_id="memory-groom",
        )
        if task is not None:
            summary["merges_queued"] += 1
    return summary
