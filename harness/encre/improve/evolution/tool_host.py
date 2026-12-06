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

"""The dream's hands: the existing tool registry, under a night gate.

The distiller's math decides *what* deserves a look; the model names *why*;
this module supplies the *eyes*: it reuses the loop's live
:class:`~encre.tools.registry.ToolRegistry` -- the same built-in tools, the
same plugin tools, the same MCP connectors the daytime agent uses -- so the
nightly inspection never grows a second file-reading or command-running
implementation.

What makes it safe to run unattended at night is one math gate applied to
every call:

* **destructive tools: never.**  ``is_destructive(args)`` refuses the call
  outright; no config flag can override this.
* **read-only by default.**  A tool is admitted only when
  ``is_readonly(args)`` is ``True`` -- the same predicate the daytime
  permission engine trusts, so "read-only" has exactly one meaning
  project-wide.  Side-effect tools require the explicit
  ``dream_tool_write`` config switch (the user's choice, off by default).
* **budget-capped.**  ``dream_tool_budget`` calls per dream pass (default
  12); the counter resets each pass.  A reflection must stay a reflection.
* **fully audited.**  Every call -- admitted or refused -- appends to the
  ``tool_calls.jsonl`` ledger next to the other evolution ledgers.

Shortcut (``.lnk``) resolution is hosted here too: the environment observer
tracks Recent-shortcut *names*, and an inspection needs the target path.
The resolution is stdlib COM via ctypes (no new dependency) and degrades to
"" when it cannot resolve -- a guess is never read.
"""

from __future__ import annotations

import asyncio
import os
import time
from typing import Any

from encre.logging_config import get_logger
from encre.paths import get_data_dir
from encre.storage.io import append_jsonl

logger = get_logger(__name__)

__all__ = ["EvolutionToolHost", "resolve_lnk_target"]

#: Hard ceiling on evidence text one tool call may contribute.
_MAX_RESULT_CHARS = 4000

#: Wall-clock limit for a single tool call (the dream must not hang).
_CALL_TIMEOUT_SECONDS = 60.0

#: Fallback budget when the config does not name one.
_DEFAULT_BUDGET = 12

#: Deep-exploration default: when the ``deep_exploration`` switch is on the
#: dream is allowed a much larger per-pass call budget -- it then inspects
#: the real workspace, which needs dozens of reads, not a handful.  Still
#: bounded, still audited, still read-only unless ``dream_tool_write``.
_DEFAULT_DEEP_BUDGET = 60

#: Default master switch (explicit opt-in, like every observation channel).
_DEFAULT_TOOLS_ENABLED = False


def _tool_audit_path() -> str:
    """Path of the dream tool-call ledger (ciphertext at rest)."""
    return str(get_data_dir() / "memory" / "evolution" / "tool_calls.jsonl")


def _evolution_config() -> dict[str, Any]:
    """Hot-read the shared evolution config (missing -> safe defaults)."""
    try:
        from encre.memdir.consolidation import load_evolution_config

        return load_evolution_config()
    except Exception:
        logger.debug("exception suppressed", exc_info=True)
        return {}


# ---------------------------------------------------------------------------
# Windows shortcut resolution (stdlib COM via ctypes; no new dependency)
# ---------------------------------------------------------------------------

def resolve_lnk_target(lnk_path: str) -> str:
    """Resolve a Windows ``.lnk`` shortcut to its target path ("" on failure).

    Uses the shell's IShellLink COM interface through ctypes -- the same
    mechanism Explorer itself uses.  Any failure (non-Windows, missing
    interface, dangling target) degrades to an empty string: the caller
    treats an unresolvable shortcut as uninspectable instead of guessing.
    """
    import sys

    if sys.platform != "win32":
        return ""
    try:
        import ctypes
        from ctypes import wintypes

        CLSID_ShellLink = ctypes.c_wchar_p("{00021401-0000-0000-C000-000000000046}")
        IID_IShellLinkW = ctypes.c_wchar_p("{000214F9-0000-0000-C000-000000000046}")
        ole32 = ctypes.windll.ole32
        ole32.CoInitialize(None)
        punk = ctypes.c_void_p()
        try:
            hr = ole32.CoCreateInstance(
                ctypes.byref(CLSID_ShellLink),
                None,
                1,  # CLSCTX_INPROC_SERVER
                ctypes.byref(IID_IShellLinkW),
                ctypes.byref(punk),
            )
            if hr != 0 or not punk:
                return ""
            # Read IShellLinkW::GetPath (vtable slot 3, after QueryInterface /
            # AddRef / Release) straight from the object's vtable: fFlags =
            # SLGP_RAWPATH(4) yields the raw target path.
            vtbl = ctypes.cast(
                ctypes.cast(punk, ctypes.POINTER(ctypes.c_void_p)).contents,
                ctypes.POINTER(ctypes.c_void_p),
            )
            GetPathFn = ctypes.WINFUNCTYPE(
                wintypes.HRESULT,
                ctypes.c_void_p,
                wintypes.LPWSTR,
                ctypes.c_int,
                ctypes.c_void_p,
                wintypes.DWORD,
            )(vtbl[3])
            buf = ctypes.create_unicode_buffer(1024)
            if GetPathFn(punk, buf, 1024, None, 4) != 0:
                return ""
            target = str(buf.value or "").strip()
            return target if (target and os.path.isfile(target)) else ""
        finally:
            try:
                ole32.CoUninitialize()
            except Exception:
                logger.debug("exception suppressed", exc_info=True)
    except Exception:
        logger.debug("[evolution.tool_host] lnk resolution failed", exc_info=True)
        return ""


# ---------------------------------------------------------------------------
# The host
# ---------------------------------------------------------------------------

class EvolutionToolHost:
    """The nightly tool gate over the loop's live tool registry.

    Args:
        registry_getter: ``() -> ToolRegistry`` resolved at call time, so the
            host may be built before the registry exists (wiring order) and
            plugin hot-registration is picked up automatically.
    """

    def __init__(self, registry_getter: Any) -> None:
        self._registry_getter = registry_getter
        self._used: int = 0

    # -- budget ------------------------------------------------------------

    def reset_pass(self) -> None:
        """Reset the per-pass budget (the consolidator calls this per pass)."""
        self._used = 0

    def _budget(self, cfg: dict[str, Any]) -> int:
        """Max calls this pass, from the shared config (hot-read).

        Deep-exploration passes (the ``deep_exploration`` switch) get the
        larger ``deep_tool_budget``: inspecting a real workspace takes
        dozens of gated reads, not a handful.
        """
        try:
            if bool(cfg.get("deep_exploration", False)):
                return max(0, int(cfg.get("deep_tool_budget", _DEFAULT_DEEP_BUDGET)))
            return max(0, int(cfg.get("dream_tool_budget", _DEFAULT_BUDGET)))
        except (TypeError, ValueError):
            return _DEFAULT_BUDGET

    def remaining(self) -> int:
        """Calls left in the current pass (config hot-read)."""
        cfg = _evolution_config()
        return max(0, self._budget(cfg) - self._used)

    # -- the gate -----------------------------------------------------------

    def _admit(
        self, tool: Any, args: dict[str, Any], allow_write: bool
    ) -> str | None:
        """The math gate.  Returns a refusal reason, or ``None`` to admit."""
        try:
            if tool.is_destructive(args):
                return "destructive tools never run in the dream"
            readonly = bool(tool.is_readonly(args))
        except Exception:
            return "tool safety probe failed"
        if not readonly and not allow_write:
            return "non-readonly tool requires the dream_tool_write switch"
        try:
            problem = tool.validate_input(args)
        except Exception:
            problem = "argument validation failed"
        if problem:
            return f"invalid arguments: {problem}"
        return None

    async def invoke_async(
        self, tool_name: str, args: dict[str, Any]
    ) -> dict[str, Any] | None:
        """Run one gated tool call; return a structured result or ``None``.

        The result dict carries ``ok``, ``tool``, ``result`` (capped) and,
        for refusals, ``refused``.  ``None`` means "budget exhausted or
        registry unavailable" -- the caller treats it as end-of-inspection.
        """
        cfg = _evolution_config()
        if not bool(cfg.get("dream_tools_enabled", _DEFAULT_TOOLS_ENABLED)):
            return None
        if self._used >= self._budget(cfg):
            return None
        registry = self._registry_getter() if self._registry_getter else None
        getter = getattr(registry, "get", None)
        tool = getter(tool_name) if callable(getter) else None
        if tool is None:
            self._audit(tool_name, args, "registry-missing", False)
            return None
        allow_write = bool(cfg.get("dream_tool_write", False))
        refusal = self._admit(tool, dict(args or {}), allow_write)
        if refusal:
            self._audit(tool_name, args, refusal, False)
            return {"ok": False, "tool": tool_name, "result": "", "refused": refusal}
        self._used += 1
        try:
            result = await asyncio.wait_for(
                tool.execute(**dict(args or {})), timeout=_CALL_TIMEOUT_SECONDS
            )
        except Exception as exc:
            self._audit(tool_name, args, f"error: {exc}", False)
            return {"ok": False, "tool": tool_name, "result": "", "refused": str(exc)}
        text = str(result or "")
        self._audit(tool_name, args, "ok", True, chars=len(text))
        return {
            "ok": True,
            "tool": tool_name,
            "result": text[:_MAX_RESULT_CHARS],
        }

    def invoke(self, tool_name: str, args: dict[str, Any]) -> dict[str, Any] | None:
        """Sync wrapper for daemon threads (the consolidator's dream window).

        Safe when no event loop runs in this thread; when one does, the call
        is refused rather than nested -- a reflection never blocks a turn.
        """
        try:
            asyncio.get_running_loop()
        except RuntimeError:
            return asyncio.run(self.invoke_async(tool_name, args))
        return None

    # -- audit ---------------------------------------------------------------

    def _audit(
        self,
        tool_name: str,
        args: dict[str, Any],
        outcome: str,
        ok: bool,
        *,
        chars: int = 0,
    ) -> None:
        """Append one call record to the ledger (failure logged only)."""
        try:
            append_jsonl(
                _tool_audit_path(),
                {
                    "ts": time.time(),
                    "tool": str(tool_name),
                    "args": {
                        k: str(v)[:200] for k, v in dict(args or {}).items()
                    },
                    "outcome": str(outcome)[:200],
                    "ok": bool(ok),
                    "result_chars": int(chars),
                    "used": self._used,
                },
            )
        except Exception:
            logger.debug("[evolution.tool_host] audit append failed", exc_info=True)
