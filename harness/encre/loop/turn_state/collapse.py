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

import logging
from typing import Any

logger = logging.getLogger(__name__)

# How many of the most-recent tool results to keep verbatim.  Older tool
# results beyond this window are collapsed to one-line stubs.
COLLAPSE_KEEP_RECENT_TOOL_RESULTS = 8
# Minimum tool-result length before it's worth collapsing -- short results
# are already cheap to keep.
COLLAPSE_MIN_RESULT_CHARS = 200


def collapse_old_tool_outputs(
    messages: list[dict[str, Any]],
    keep_recent: int = COLLAPSE_KEEP_RECENT_TOOL_RESULTS,
    min_chars: int = COLLAPSE_MIN_RESULT_CHARS,
) -> list[dict[str, Any]]:
    """Collapse old tool-result messages into one-line stubs.

    A deterministic, LLM-free collapse pass: the most recent *keep_recent*
    tool results are preserved verbatim, and every older tool result longer
    than *min_chars* is replaced by a privacy-safe one-line stub that only
    records the tool name and total length (no call id, no preview text).
    Assistant messages with ``tool_calls`` are preserved (the stubs still
    reference the pair id so the API's tool-call/tool-result pairing stays
    valid).
    """
    if not messages:
        return list(messages)

    tool_indices = [i for i, m in enumerate(messages) if m.get("role") == "tool"]
    if len(tool_indices) <= keep_recent:
        return list(messages)

    old_tool_idx = set(tool_indices[:-keep_recent]) if keep_recent > 0 else set(tool_indices)

    out: list[dict[str, Any]] = []
    for i, m in enumerate(messages):
        if i in old_tool_idx and m.get("role") == "tool":
            content = m.get("content", "")
            if isinstance(content, str) and len(content) > min_chars:
                stub = (
                    f"[collapsed tool result: {m.get('name', 'tool')} "
                    f"({len(content)} chars)]"
                )
                collapsed = dict(m)
                collapsed["content"] = stub
                collapsed["_collapsed"] = True
                out.append(collapsed)
                continue
        out.append(dict(m))
    return out


def count_collapsed(messages: list[dict[str, Any]]) -> int:
    """Return how many messages in *messages* were collapsed to stubs."""
    return sum(1 for m in messages if m.get("_collapsed"))
