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

"""Regression tests for the skill-crystallisation ledger path."""

from __future__ import annotations

from encre.improve.evolution.port import SkillCrystallisationStrategy


def test_skill_ledger_uses_parent_directory(tmp_path, monkeypatch):
    monkeypatch.setenv("ENCRE_DATA_DIR", str(tmp_path))
    ledger = tmp_path / "memory" / "evolution" / "skill_candidates.json"
    ledger.parent.mkdir(parents=True)
    ledger.write_text('{"counts":{"abc":1}}', encoding="utf-8")

    strategy = SkillCrystallisationStrategy(lambda: None)

    assert strategy._ledger_path == ledger
    assert ledger.is_file()
    assert ledger.read_text(encoding="utf-8") == '{"counts":{"abc":1}}'


def test_skill_ledger_creates_parent_not_file_directory(tmp_path, monkeypatch):
    monkeypatch.setenv("ENCRE_DATA_DIR", str(tmp_path))

    strategy = SkillCrystallisationStrategy(lambda: None)

    ledger = tmp_path / "memory" / "evolution" / "skill_candidates.json"
    assert strategy._ledger_path == ledger
    assert ledger.parent.is_dir()
    assert not ledger.is_dir()
