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

"""EA skill-creator skill plugin."""

from encre.pluginapi import EncrePlugin, PluginManifest, PluginSource


def create_plugin() -> EncrePlugin:
    """Instantiate and return the skill-creator plugin.

    The plugin loader calls this factory to obtain a configured
    `encre.pluginapi.EncrePlugin` instance.

    Returns:
        A configured `_SkillPlugin` instance ready for registration with the
        Encre Agent plugin system.
    """
    return _SkillPlugin()


class _SkillPlugin(EncrePlugin):
    """Encre plugin that provides the skill-creator skill.

    Inherits from `encre.pluginapi.EncrePlugin` and declares a class-level
    `PluginManifest` describing the plugin's identity, capabilities, and
    safety classification. The manifest marks the `skill-creator` skill as
    provided (`provides_skills`) and the plugin as a bundled system-default
    skill.
    """

    manifest = PluginManifest(
        name="ea-skill-skill-creator",
        display_name="Skill Creator",
        icon="package-plus",
        version="0.5.1",
        description="EA (Encre Agent) system-default skill: skill-creator.",
        author="Dunimd Team <dunimd@outlook.com>",
        license="Apache-2.0",
        homepage="https://github.com/mf2023/Encre",
        source=PluginSource.BUNDLED,
        tier="system-default",
        dependencies=[],
        engines={"encre": ">=0.5"},
        tags=["system-default", "skill", "dev"],
        provides_skills=["skill-creator"],
        activation_events=[],
        permissions=[],
    )
