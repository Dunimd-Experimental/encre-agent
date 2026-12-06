"""Characterization tests for the browser tab-management mixin.

Locks the CURRENT decision logic of `BrowserTabMixin` (`list_tabs` /
`switch_tab`) using a test-double host that supplies the CDP state and
stubs the async host helpers -- no real CDP connection required.
"""
from __future__ import annotations

import asyncio

from encre.computer._browser_tabs import BrowserTabMixin


class _FakeHost(BrowserTabMixin):
    """Provides the CDP state + stubs the host helpers the mixin calls."""

    def __init__(self, targets, current=0):
        self._page_targets = targets
        self._current_target_index = current
        self.ticked = False
        self.switched_to = None

    async def _ensure_browser(self):
        return None

    async def _refresh_targets(self):
        return None

    def _tick(self):
        self.ticked = True

    async def _switch_to_target(self, tid):
        self.switched_to = tid


def _targets():
    return [
        {"id": "t1", "url": "https://a", "title": "A"},
        {"id": "t2", "url": "https://b", "title": "B"},
    ]


def test_list_tabs_formats_targets_with_active_flag():
    host = _FakeHost(_targets(), current=1)
    tabs = asyncio.run(host.list_tabs())
    assert [t["targetId"] for t in tabs] == ["t1", "t2"]
    assert [t["url"] for t in tabs] == ["https://a", "https://b"]
    assert [t["active"] for t in tabs] == [False, True]
    assert tabs[0]["index"] == 0


def test_switch_tab_valid_index_returns_true_and_updates():
    host = _FakeHost(_targets(), current=0)
    ok = asyncio.run(host.switch_tab(1))
    assert ok is True
    assert host._current_target_index == 1
    assert host.switched_to == "t2"
    assert host.ticked is True


def test_switch_tab_negative_index_returns_false():
    host = _FakeHost(_targets(), current=0)
    assert asyncio.run(host.switch_tab(-1)) is False


def test_switch_tab_out_of_range_returns_false():
    host = _FakeHost(_targets(), current=0)
    assert asyncio.run(host.switch_tab(5)) is False
