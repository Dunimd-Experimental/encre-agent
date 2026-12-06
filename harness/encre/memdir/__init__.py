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

from encre.memdir.arbitration import (
    ArbitrationExecutor,
    ArbitrationQueue,
    ArbitrationTask,
)
from encre.memdir.competence import CompetenceTracker
from encre.memdir.consolidation import evolution_snapshot
from encre.memdir.layers import (
    DecayState,
    LinkRelation,
    MemoryEntry,
    MemoryLayerStore,
    MemoryLink,
    MemorySearchHit,
    MemoryType,
)
from encre.memdir.observe import EnvironmentObserver, SessionStyleTracker
from encre.memdir.recall import EmbeddingBackend, RecallEngine, RecallHit
from encre.memdir.semantic import (
    ConsolidationAction,
    MemoryConsolidator,
    SearchResult,
    SemanticMemorySearch,
    WorkingMemory,
)
from encre.memdir.system import EncreMemorySystem, EntrypointResult, MemoryHeader

__all__ = [
    "ArbitrationExecutor",
    "ArbitrationQueue",
    "ArbitrationTask",
    "CompetenceTracker",
    "ConsolidationAction",
    "DecayState",
    "EmbeddingBackend",
    "EncreMemorySystem",
    "EntrypointResult",
    "EnvironmentObserver",
    "LinkRelation",
    "MemoryConsolidator",
    "MemoryEntry",
    "MemoryHeader",
    "MemoryLayerStore",
    "MemoryLink",
    "MemorySearchHit",
    "MemoryType",
    "RecallEngine",
    "RecallHit",
    "SearchResult",
    "SemanticMemorySearch",
    "SessionStyleTracker",
    "WorkingMemory",
    "evolution_snapshot",
]
