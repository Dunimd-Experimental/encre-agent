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

"""Observers: what the agent can learn without being told.

Two information channels feed self-evolution besides the user's own words:

* :class:`SessionStyleTracker` -- pure per-turn statistics over the user's
  messages (script ratio, message length, code-fence usage).  Nothing here is
  language-specific: "CJK script share" is a Unicode-range measurement, not a
  keyword list.  When a statistic stabilises (low relative variance over a
  window) it is published once as a ``memory_candidate`` through the regular
  judge->store path, so observation never bypasses the graph.
* :class:`EnvironmentObserver` -- a daemon sampler of the machine the user
  actually works on.  On Windows it snapshots the foreground window title
  periodically (a 24h usage histogram emerges from pure counting) and diffs
  the Recent-shortcuts folder for newly touched files.  Both scans are
  individually toggleable and OFF-by-default flags are stored in the
  evolution config; a disabled observer costs one boolean check.

Also hosted here: :func:`intake_explicit_suggestion`, the intake function the
settings UI will call to turn a user-written suggestion into a graph node.
Explicit suggestions carry ``origin="explicit_suggestion"`` and a high initial
confidence -- what the user *said* outranks what the agent *guessed*; the
model-facing ``memory_create`` tool deliberately cannot set that origin, so
a model can never fake an explicit source.

All state lives under ``<data>/memory/evolution/`` via
:mod:`encre.secure_io` (ciphertext at rest).
"""

from __future__ import annotations

import os
import statistics
import sys
import threading
import time
from collections import deque
from typing import Any

from encre.logging_config import get_logger
from encre.paths import get_data_dir
from encre.storage.io import append_jsonl, read_json, write_json

logger = get_logger(__name__)

__all__ = [
    "APP_POLL_SECONDS",
    "STYLE_WINDOW",
    "EnvironmentObserver",
    "SessionStyleTracker",
    "intake_explicit_suggestion",
]

#: Foreground-window sampling interval (seconds).
APP_POLL_SECONDS = 60.0

#: Rolling message window behind every style statistic.
STYLE_WINDOW = 200

#: Stabilisation gates: the style window needs at least this many samples and
#: a relative standard deviation below this bound before a preference node is
#: published (one publication per stabilised statistic until it flips).
STYLE_MIN_SAMPLES = 12
STYLE_MAX_REL_VAR = 0.25

#: An app counts as a stable habit after being seen on this many distinct days.
ENV_APP_MIN_DAYS = 2

#: Recent-file diff: at most this many new-file candidates are published per
#: day, so a bulk copy never floods the graph.
ENV_FILE_DAILY_CAP = 2


def _evolution_dir() -> str:
    """The encrypted state directory shared by all evolution subsystems."""
    return str(get_data_dir() / "memory" / "evolution")


# ---------------------------------------------------------------------------
# Explicit suggestion channel (settings UI -> graph)
# ---------------------------------------------------------------------------


def intake_explicit_suggestion(
    bus: Any,
    content: str,
    session_id: str = "",
    reason: str = "",
) -> str:
    """Turn a user-written suggestion into a high-confidence graph node.

    This is the ONLY write path allowed to stamp ``origin=explicit_suggestion``:
    it lives in the harness, takes no model input, and the model-facing
    ``memory_create`` schema cannot reach it.  The candidate rides the regular
    ``memory_candidate`` event, so the store buffers it and the curator wires
    it exactly like every other belief -- the graph never grows a second
    intake mechanism.

    Args:
        bus: The event backbone to publish on.
        content: The suggestion statement (a refined standalone sentence).
        session_id: Session to attribute the node to (may be empty).
        reason: Optional free-text provenance from the user.

    Returns:
        ``"ok"`` on publish, or an error string the UI can show directly.
    """
    text = str(content or "").strip()
    if not text:
        return "Error: suggestion text is required."
    if bus is None:
        return "Error: event backbone unavailable."
    try:
        from encre.memdir.judgment import MemoryCandidate

        candidate = MemoryCandidate(
            content=text,
            significance=0.9,
            reasons=[reason] if reason else ["explicit user suggestion"],
            suggested_type="preference",
            session_id=str(session_id or ""),
            metadata={
                "origin": "explicit_suggestion",
                "full_content": text,
                "experience_kind": "explicit_suggestion",
            },
        )
        bus.publish(
            "memory_candidate",
            session_id=str(session_id or ""),
            payload=candidate.to_dict(),
        )
        append_jsonl(
            os.path.join(_evolution_dir(), "explicit.jsonl"),
            {"ts": time.time(), "content": text, "reason": reason, "session_id": session_id},
        )
        return "ok"
    except Exception as e:
        logger.warning("[memdir.observe] explicit suggestion intake failed", exc_info=True)
        return f"Error: {e}"


# ---------------------------------------------------------------------------
# Session style statistics
# ---------------------------------------------------------------------------


class SessionStyleTracker:
    """Rolling, lexicon-free statistics over the user's messages.

    Every observation is a triple: (CJK-script share, message length,
    code-fence presence).  A statistic that stabilises over the rolling window
    is published once as a preference candidate -- e.g. a user who has sent
    90% CJK-script messages for two weeks gets that fact into the graph, and
    the answer-language behaviour follows from the graph instead of a hardcoded
    locale check.
    """

    def __init__(self, state_path: str | None = None) -> None:
        self._path = state_path or os.path.join(_evolution_dir(), "style.json")
        self._lock = threading.Lock()
        self._samples: deque[dict[str, float]] = deque(maxlen=STYLE_WINDOW)
        self._published: set[str] = set()
        self._load()
        self._bus: Any = None

    def _load(self) -> None:
        """Load prior aggregates (defensive: corrupt -> fresh)."""
        try:
            data = read_json(self._path)
            if isinstance(data, dict):
                for s in data.get("recent") or []:
                    if isinstance(s, dict):
                        self._samples.append(s)
                self._published = set(data.get("published") or [])
        except Exception:
            logger.debug("exception suppressed", exc_info=True)

    def _save(self) -> None:
        """Persist aggregates (failure logged only)."""
        try:
            write_json(
                self._path,
                {"recent": list(self._samples), "published": sorted(self._published)},
            )
        except Exception:
            logger.warning("[memdir.observe] failed to persist style state", exc_info=True)

    def attach(self, bus: Any) -> None:
        """Bind the bus this tracker publishes stabilised preferences on."""
        self._bus = bus

    @staticmethod
    def _cjk_ratio(text: str) -> float:
        """Share of CJK ideographs among all letters in the text (0.0-1.0).

        Pure Unicode-range counting: no script is named in code, the ratio
        itself is the signal.  A message with no letters at all yields 0.0.
        """
        cjk = 0
        letters = 0
        for ch in text:
            code = ord(ch)
            if (0x4E00 <= code <= 0x9FFF) or (0x3400 <= code <= 0x4DBF):
                cjk += 1
                letters += 1
            elif ch.isalpha():
                letters += 1
        return cjk / letters if letters else 0.0

    def observe_user_message(self, content: str) -> None:
        """Fold one user message into the rolling statistics."""
        text = str(content or "").strip()
        if not text:
            return
        sample = {
            "cjk": round(self._cjk_ratio(text), 4),
            "len": float(len(text)),
            "code": 1.0 if "```" in text else 0.0,
            "ts": time.time(),
        }
        with self._lock:
            self._samples.append(sample)
            self._save()
        self._maybe_publish()

    def _maybe_publish(self) -> None:
        """Publish stabilised style facts through the regular candidate path."""
        bus = self._bus
        if bus is None or len(self._samples) < STYLE_MIN_SAMPLES:
            return
        with self._lock:
            window = list(self._samples)[-40:]
        ratios = [s["cjk"] for s in window if s["cjk"] > 0.0]
        # A dominant script requires most messages to carry one at all.
        if len(ratios) >= STYLE_MIN_SAMPLES:
            mean = statistics.fmean(ratios)
            rel = (statistics.pstdev(ratios) / mean) if mean > 0 else 1.0
            dominant = "cjk" if mean >= 0.5 else "latin"
            key = f"script:{dominant}"
            if rel < STYLE_MAX_REL_VAR and dominant not in self._published:
                share = mean if dominant == "cjk" else 1.0 - mean
                self._publish(
                    content=(
                        f"User messages are predominantly {dominant}-script "
                        f"(share {share:.2f} over the last {len(ratios)} messages); "
                        "mirror the dominant script when replying."
                    ),
                    key=key,
                    significance=0.55,
                )
        code_share = statistics.fmean([s["code"] for s in window])
        if code_share >= 0.5 and "code_heavy" not in self._published:
            self._publish(
                content=(
                    f"User frequently includes code blocks in messages "
                    f"(share {code_share:.2f} over the last {len(window)} messages); "
                    "code-first replies fit this user."
                ),
                key="code_heavy",
                significance=0.5,
            )

    def _publish(self, content: str, key: str, significance: float) -> None:
        """Publish one style candidate; re-publish only after a real flip."""
        from encre.memdir.judgment import MemoryCandidate

        try:
            candidate = MemoryCandidate(
                content=content,
                significance=significance,
                reasons=["stabilised session statistic"],
                suggested_type="preference",
                session_id="style",
                metadata={"origin": "session_observation", "experience_kind": "style"},
            )
            if self._bus is not None:
                self._bus.publish(
                    "memory_candidate", session_id="style", payload=candidate.to_dict()
                )
            with self._lock:
                self._published.add(key)
                self._save()
        except Exception:
            logger.warning("[memdir.observe] style publish failed", exc_info=True)

    def directive(self) -> str:
        """Render the current style snapshot for the context compiler."""
        with self._lock:
            if not self._samples:
                return ""
            window = list(self._samples)[-40:]
        ratios = [s["cjk"] for s in window if s["cjk"] > 0.0]
        avg_len = statistics.fmean([s["len"] for s in window])
        code_share = statistics.fmean([s["code"] for s in window])
        script = "-"
        if ratios:
            mean = statistics.fmean(ratios)
            script = "cjk" if mean >= 0.5 else "latin"
        lines = [
            "## Self-Evolution: User Style",
            "",
            f"- dominant script: {script} (rolling window {len(window)} messages)",
            f"- average message length: {avg_len:.0f} chars",
            f"- messages containing code blocks: {code_share:.0%}",
        ]
        return "\n".join(lines)


# ---------------------------------------------------------------------------
# Environment observation (app rhythm + recent-file landscape)
# ---------------------------------------------------------------------------


def _foreground_app() -> str:
    """Best-effort foreground application key from the active window title.

    Windows-only via ctypes (stdlib, no new dependency).  The app key is the
    title's leading segment -- window titles lead with the app display name
    far more often than not ("Visual Studio Code - foo.py", "微信").
    Non-Windows platforms return "" and the sampler idles.
    """
    if sys.platform != "win32":
        return ""
    try:
        import ctypes

        user32 = ctypes.windll.user32
        hwnd = user32.GetForegroundWindow()
        if not hwnd:
            return ""
        length = user32.GetWindowTextLengthW(hwnd)
        if length <= 0:
            return ""
        buf = ctypes.create_unicode_buffer(length + 1)
        user32.GetWindowTextW(hwnd, buf, length + 1)
        title = str(buf.value or "").strip()
        if not title:
            return ""
        for sep in (" - ", " — ", " | "):
            if sep in title:
                title = title.split(sep, 1)[0]
                break
        return title[:40]
    except Exception:
        return ""


class EnvironmentObserver:
    """Background sampler turning machine usage into rhythm statistics.

    Two independent, individually toggleable scans (both default OFF until the
    settings surface flips them on -- observing the user's machine must be an
    explicit choice, the config is the choice):

    * **app rhythm** -- the foreground window title is sampled every
      :data:`APP_POLL_SECONDS`; per-app counts and the set of distinct days
      accumulate into a histogram.  An app seen on
      :data:`ENV_APP_MIN_DAYS` distinct days is published once as a preference
      candidate (habit-grade evidence).
    * **file landscape** -- the Recent-shortcuts folder is diffed against a
      snapshot; genuinely new files are published as fact candidates, capped
      per day (:data:`ENV_FILE_DAILY_CAP`).

    The sampler thread is a daemon, exception-isolated, and never touches
    file *contents* -- paths and titles are metadata, not private text.
    """

    def __init__(self, state_path: str | None = None) -> None:
        self._path = state_path or os.path.join(_evolution_dir(), "environment.json")
        self._lock = threading.Lock()
        self._state: dict[str, Any] = {}
        self._bus: Any = None
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None
        self._load()
        self._load_config()

    # -- state ------------------------------------------------------------

    def _load(self) -> None:
        """Load prior rhythm state (defensive: corrupt -> fresh)."""
        try:
            data = read_json(self._path)
            if isinstance(data, dict):
                self._state = data
        except Exception:
            logger.debug("exception suppressed", exc_info=True)

    def _load_config(self) -> None:
        """Read the shared evolution config (toggles live there)."""
        try:
            from encre.memdir.consolidation import load_evolution_config

            cfg = load_evolution_config()
            self._app_enabled = bool(cfg.get("env_app_scan", False))
            self._files_enabled = bool(cfg.get("env_file_scan", False))
        except Exception:
            logger.debug("exception suppressed", exc_info=True)
            self._app_enabled = False
            self._files_enabled = False

    def _save(self) -> None:
        """Persist rhythm state (failure logged only)."""
        try:
            write_json(self._path, self._state)
        except Exception:
            logger.warning("[memdir.observe] failed to persist environment state", exc_info=True)

    def attach(self, bus: Any) -> None:
        """Bind the bus and ensure the sampler is running.

        The thread is ALWAYS started: the tick no-ops while both scans are
        disabled (one small config read per pass -- the documented cost of
        the off state), and hot-reading the toggles each tick means flipping
        a scan on in the settings panel takes effect on the next pass, with
        no restart and no re-attach.
        """
        self._bus = bus
        self.start()

    def start(self) -> None:
        """Start the daemon sampler thread (idempotent)."""
        if self._thread is not None and self._thread.is_alive():
            return
        self._stop.clear()
        self._thread = threading.Thread(
            target=self._run, name="memdir-env-observer", daemon=True
        )
        self._thread.start()

    def stop(self) -> None:
        """Signal the sampler thread to stop."""
        self._stop.set()

    def _run(self) -> None:
        """Sampler loop: one tick immediately, then one per poll interval."""
        while True:
            try:
                self._tick()
            except Exception:
                logger.warning("[memdir.observe] environment tick failed", exc_info=True)
            if self._stop.wait(APP_POLL_SECONDS):
                return

    def _tick(self) -> None:
        """One sampling pass: app sighting + recent-file diff."""
        # Hot-read the toggles: the settings panel can flip a scan on while
        # the sampler is running -- the next tick honours it (one small
        # config read per pass, the same cost the disabled state pays).
        self._load_config()
        today = time.strftime("%Y-%m-%d")
        with self._lock:
            if self._app_enabled:
                app = _foreground_app()
                if app:
                    apps: dict[str, Any] = self._state.setdefault("apps", {})
                    rec: dict[str, Any] = apps.setdefault(
                        app, {"count": 0, "days": [], "hours": [0] * 24, "published": False}
                    )
                    rec["count"] = int(rec["count"]) + 1
                    hour = time.localtime().tm_hour
                    rec["hours"][hour] = int(rec["hours"][hour]) + 1
                    if today not in rec["days"]:
                        rec["days"].append(today)
                    self._state["last_seen"] = time.time()
            if self._files_enabled:
                self._scan_recent(today)
            self._save()
        if self._app_enabled:
            self._maybe_publish_apps()
        if self._files_enabled:
            self._publish_new_files()

    def _scan_recent(self, today: str) -> None:
        """Diff the Recent-shortcuts folder against the stored snapshot."""
        recent_dir = os.path.join(
            os.environ.get("APPDATA", ""), "Microsoft", "Windows", "Recent"
        )
        if not os.path.isdir(recent_dir):
            return
        try:
            names = {
                n
                for n in os.listdir(recent_dir)
                if n.lower().endswith(".lnk") and not n.startswith("~")
            }
        except OSError:
            return
        seen: dict[str, Any] = self._state.setdefault("recent_files", {})
        day = seen.setdefault("_day", today)
        published_today = int(seen.get("_published_today", 0))
        if day != today:
            seen["_day"] = today
            published_today = 0
        fresh = [n for n in names if n not in seen]
        # Mark the current names as seen (bounded: prune the oldest marks
        # beyond the cap) -- without this the same names would re-qualify as
        # "new" on every diff and every following day.
        for name in names:
            seen[name] = True
        stale = [
            k for k in seen if not str(k).startswith("_")
        ]
        for k in stale[: max(0, len(stale) - 2000)]:
            seen.pop(k, None)
        seen["_new"] = fresh[:ENV_FILE_DAILY_CAP]
        seen["_published_today"] = published_today

    def _maybe_publish_apps(self) -> None:
        """Publish habit-grade app preferences (seen on enough distinct days)."""
        bus = self._bus
        if bus is None:
            return
        with self._lock:
            apps = self._state.get("apps") or {}
            pending = [
                (name, rec)
                for name, rec in apps.items()
                if len(rec.get("days") or []) >= ENV_APP_MIN_DAYS and not rec.get("published")
            ][:3]
        from encre.memdir.judgment import MemoryCandidate

        for name, rec in pending:
            hours = rec.get("hours") or [0] * 24
            peak = max(range(24), key=lambda h: int(hours[h]))
            candidate = MemoryCandidate(
                content=(
                    f"User habitually opens application '{name}' "
                    f"(seen on {len(rec.get('days') or [])} distinct days, "
                    f"peak hour {peak:02d}:00)."
                ),
                significance=0.5,
                reasons=["stable environment observation"],
                suggested_type="preference",
                session_id="environment",
                metadata={"origin": "env_scan", "experience_kind": "app_rhythm"},
            )
            try:
                bus.publish(
                    "memory_candidate", session_id="environment", payload=candidate.to_dict()
                )
                with self._lock:
                    rec["published"] = True
                    self._save()
            except Exception:
                logger.warning("[memdir.observe] app publish failed", exc_info=True)

    def _publish_new_files(self) -> None:
        """Publish the day's new Recent files, within the daily cap."""
        bus = self._bus
        if bus is None:
            return
        with self._lock:
            seen = self._state.get("recent_files") or {}
            fresh = list(seen.get("_new") or [])
            seen["_new"] = []
            published = int(seen.get("_published_today", 0))
            self._save()
        if not fresh or published >= ENV_FILE_DAILY_CAP:
            return
        from encre.memdir.judgment import MemoryCandidate

        for name in fresh[: max(0, ENV_FILE_DAILY_CAP - published)]:
            candidate = MemoryCandidate(
                content=f"User recently opened the file '{name[:-4]}' for the first time.",
                significance=0.35,
                reasons=["recent-file landscape diff"],
                suggested_type="fact",
                session_id="environment",
                metadata={"origin": "env_scan", "experience_kind": "file_landscape"},
            )
            try:
                bus.publish(
                    "memory_candidate", session_id="environment", payload=candidate.to_dict()
                )
                with self._lock:
                    seen["_published_today"] = published + 1
                    self._save()
            except Exception:
                logger.warning("[memdir.observe] file publish failed", exc_info=True)

    def directive(self) -> str:
        """Render the usage-rhythm snapshot for the context compiler."""
        with self._lock:
            apps = dict(self._state.get("apps") or {})
        if not apps:
            return ""
        ranked = sorted(apps.items(), key=lambda kv: int(kv[1].get("count", 0)), reverse=True)[:5]
        lines = [
            "## Self-Evolution: Environment Rhythm",
            "",
        ]
        for name, rec in ranked:
            hours = rec.get("hours") or [0] * 24
            peak = max(range(24), key=lambda h: int(hours[h]))
            lines.append(
                f"- {name}: {int(rec.get('count', 0))} sightings across "
                f"{len(rec.get('days') or [])} days, peak hour {peak:02d}:00"
            )
        return "\n".join(lines)
