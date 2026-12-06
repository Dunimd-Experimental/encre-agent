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

"""
Package entry point for the ea-connector-matrix plugin.

Importing this package pulls in :mod:`ea_connector_matrix.adapter`, whose
``MATRIX_ADAPTER_SPEC`` (and the ``create_plugin`` factory in
:mod:`ea_connector_matrix.plugin`) the plugin loader consumes to bridge the
Matrix gateway adapter into the platform registry.

Attribution: the connector design draws on the Hermes Agent project
(https://github.com/NousResearch/hermes-agent.git).
"""

from . import adapter
