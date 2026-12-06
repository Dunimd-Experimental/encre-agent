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

"""Public entry points for the ``ea-tool-computer-use`` plugin package.

Re-exports `create_plugin` (the harness plugin factory) and the `computer`
tool object so importers can reach both without knowing the internal module
layout. Importing the package stays cheap: the vendored ``agent-desktop``
engine binary is resolved lazily, only when a tool call is dispatched, and no
native library is ever loaded into this process.
"""

from ea_tool_computer_use.plugin import create_plugin
from ea_tool_computer_use.tool import computer_tool

__all__ = ["computer_tool", "create_plugin"]
