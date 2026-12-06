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

"""Webhook connector plugin package.

This package is the implementation surface of the ``ea-connector-webhook``
connector. ``ea_connector_webhook.adapter`` owns an aiohttp listener that
accepts signed POST requests from external systems and turns each accepted
event into one agent run; the same module also dispatches rendered answers
out to other platforms or to external services. Declarative filters and
optional route scripts live in ``ea_connector_webhook.webhook_filters``.

Importing this package re-exports the adapter submodule so consumers reach the
implementation as ``ea_connector_webhook.adapter``. The adapter class derives
from ``encre.pluginapi.gateway.BasePlatformAdapter`` and is bridged into the
gateway runner at plugin activation time by ``ea_connector_webhook.plugin``
through the gateway-adapter surface.
"""

from . import adapter
