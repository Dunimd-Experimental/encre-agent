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

from encre.pluginapi import EncrePlugin, PluginManifest, PluginSource


def create_plugin() -> EncrePlugin:
    """Build the byted-acep-api skill plugin for registration.

    The plugin loader invokes this factory at activation time to obtain the
    plugin instance. Wrapping construction in a factory keeps imports free of
    side effects and gives the loader a single stable entry point independent
    of the internal class layout.

    Returns:
        A fully configured ``_SkillPlugin`` instance ready to be registered
        with the Encre Agent plugin system.
    """
    return _SkillPlugin()


class _SkillPlugin(EncrePlugin):
    """Plugin implementation behind ``create_plugin`` for the byted-acep-api skill.

    A class-level ``manifest`` declares the plugin identity, its bundled
    system-default origin, and the ``provides_skills`` entry that publishes the
    ``byted-acep-api`` skill to the skill loader. The skill needs no activation
    hooks or extra permissions, so those manifest lists stay empty.
    """

    manifest = PluginManifest(
        name="ea-skill-byted-acep-api",
        display_name="Byted Acep API",
        icon="assets/icon.svg",
        version="0.5.1",
        description="EA (Encre Agent) system-default skill: byted-acep-api.",
        author="Dunimd Team <dunimd@outlook.com>",
        license="Apache-2.0",
        homepage="https://github.com/mf2023/Encre",
        source=PluginSource.BUNDLED,
        tier="system-default",
        dependencies=[],
        engines={"encre": ">=0.5"},
        tags=["system-default", "skill", "dev"],
        provides_skills=["byted-acep-api"],
        activation_events=[],
        permissions=[],
    )
