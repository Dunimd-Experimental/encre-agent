# Copyright © 2025-2026 Wenze Wei. All Rights Reserved.
#
# This file is part of Encre Agent.
# The Encre Agent project belongs to the Dunimd Team.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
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

"""Message-shape predicates over the model-visible conversation.

A pure leaf: this module imports nothing from :mod:`encre`, so both
:mod:`encre.compact._compaction` and :mod:`encre.session.runtime` can consult
it without the circular import that previously forced two hand-synced copies
of the same predicate.
"""

from __future__ import annotations

from typing import Any

__all__ = ["is_synthetic_user_message"]


def is_synthetic_user_message(msg: dict[str, Any]) -> bool:
    """Return ``True`` for compaction-generated user messages.

    Synthetic entries (summary blocks, active archives, archive hints and
    workspace-context blocks) are ``role: user`` but are NOT user input.

    Two callers care, for different reasons:

    * compaction anchor/key-constraint logic must skip them, otherwise a
      re-compaction of an already-compacted session anchors on an OLD summary
      instead of the real original task -- losing the original instruction and
      leaving two contradictory summaries in context (the model then repeats
      old work);
    * session user-index arithmetic (retry/rollback) must skip them to stay
      aligned with the renderer projection the frontend counts against.
    """
    return bool(
        msg.get("is_synthetic")
        or msg.get("is_compact_summary")
        or msg.get("is_compact_active_archive")
        or msg.get("is_compact_attachments")
        or msg.get("is_compact_archive_hint")
        or msg.get("is_compact_context")
        or msg.get("is_compact_boundary")
    )
