#!/usr/bin/env python3

# Copyright © 2025-2026 Wenze Wei. All Rights Reserved.
#
# This file is part of Encre.
# The Encre project belongs to the Dunimd Team.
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

"""Gateway facade for connector plugins.

Lazy delegation over the gateway platform helper modules (platform
base helpers, dedup/thread trackers, scoped locks, session keys,
pairing stores, slash access, channel directory, HTTP client limits,
platform registry).  Connector adapters must import these helpers
through this facade instead of reaching into ``encre.gateway.*``.
"""

from __future__ import annotations

from encre.pluginapi._resolver import delegate_dir, resolve_from_sources

_SOURCES: tuple[str, ...] = (
    "encre.config",
    "encre.gateway.config",
    "encre.gateway.platforms.base",
    "encre.gateway.platforms.helpers",
    "encre.gateway.platforms._http_client_limits",
    "encre.gateway.platform_registry",
    "encre.gateway.status",
    "encre.gateway.session",
    "encre.gateway.pairing",
    "encre.gateway.slash_access",
    "encre.gateway.channel_directory",
    "encre.gateway.sticker_cache",
    "encre.gateway.whatsapp_identity",
)

_cache: dict = {}


def __getattr__(name: str):
    return resolve_from_sources(name, _SOURCES, _cache)


def __dir__() -> list[str]:
    return delegate_dir(_SOURCES, _cache)
