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

"""Human-looking pointer motion for the desktop engine.

The accessibility tree gives us an element, not a mouse path. When an action
has to be delivered physically (``headed``), a teleporting cursor is the most
obvious machine tell there is — and some apps misbehave when a click lands
before the pointer arrives.

This module reproduces the model the browser backend already uses
(``encre.computer._browser_input``): a quadratic bezier with a random
perpendicular bow, smoothstep velocity, per-frame hand jitter, occasional
overshoot-then-correct, and randomised frame pacing.

It needs a warm `_mcp.McpSession`: 15-30
intermediate positions per move are only affordable when a call costs a few
milliseconds instead of a process spawn.
"""

import random
from collections.abc import Awaitable, Callable

#: One tool invocation: ``(method_name, arguments) -> envelope``.
Caller = Callable[[str, dict], Awaitable[dict]]

#: Lower and upper bounds on the number of intermediate frames for one move.
MIN_STEPS = 6
MAX_STEPS = 28

#: Distance (pixels) that maps to one intermediate frame.
PIXELS_PER_STEP = 22

#: Per-frame pacing range in seconds (a 60-120 Hz cursor).
FRAME_SECONDS = (0.008, 0.018)

#: Sub-pixel jitter amplitude, applied to every frame but the final one.
JITTER = 0.6

#: Probability of landing slightly past the target and correcting.
OVERSHOOT_CHANCE = 0.2


def smoothstep(t: float) -> float:
    """Return the S-curve easing for normalised time ``t``.

    Slow at the ends, fastest through the middle, so the pointer accelerates
    out of the start and softens into the target.
    """
    return 3.0 * t * t - 2.0 * t * t * t


def plan_path(
    start: tuple[float, float],
    end: tuple[float, float],
    rng: random.Random | None = None,
) -> tuple[list[tuple[float, float]], bool]:
    """Return the intermediate points of a human-like move, plus overshoot flag.

    The path is a quadratic bezier whose control point is pushed sideways by a
    random bow (so it is never a straight laser line), sampled with smoothstep
    easing, with sub-pixel jitter on every frame but the last. Roughly one move
    in five overshoots the target by a few pixels and swings back.

    Args:
        start: Current pointer position in screen pixels.
        end: Target position in screen pixels.
        rng: Optional seeded generator, for tests.

    Returns:
        ``(points, overshot)`` — points to visit in order, ending exactly at
        ``end``.
    """
    rng = rng or random.Random()
    x0, y0 = float(start[0]), float(start[1])
    x1, y1 = float(end[0]), float(end[1])
    dx, dy = x1 - x0, y1 - y0
    dist = (dx * dx + dy * dy) ** 0.5

    if dist < 2.0:
        return [(x1, y1)], False

    steps = max(MIN_STEPS, min(MAX_STEPS, int(dist / PIXELS_PER_STEP)))

    # Perpendicular bow: scales with distance (capped) and flips side at random.
    bow = rng.uniform(-0.18, 0.18) * min(dist, 600.0)
    length = dist or 1.0
    cx = (x0 + x1) / 2.0 + (-dy / length) * bow
    cy = (y0 + y1) / 2.0 + (dx / length) * bow

    overshoot = rng.random() < OVERSHOOT_CHANCE
    tx, ty = x1, y1
    if overshoot:
        tx += dx / length * rng.uniform(2.0, 6.0)
        ty += dy / length * rng.uniform(2.0, 6.0)

    points: list[tuple[float, float]] = []
    for index in range(1, steps + 1):
        e = smoothstep(index / steps)
        if overshoot and index == steps:
            px, py = tx, ty
        else:
            inv = 1.0 - e
            px = inv * inv * x0 + 2.0 * inv * e * cx + e * e * tx
            py = inv * inv * y0 + 2.0 * inv * e * cy + e * e * ty
        if index < steps:
            px += rng.uniform(-JITTER, JITTER)
            py += rng.uniform(-JITTER, JITTER)
        points.append((px, py))

    if overshoot:
        points.append((x1, y1))
    return points, overshoot


def _fmt(point: tuple[float, float]) -> str:
    """Render a point as the engine's ``"x,y"`` coordinate string."""
    return f"{point[0]:.1f},{point[1]:.1f}"


async def move(
    call: Caller,
    start: tuple[float, float],
    end: tuple[float, float],
    *,
    rng: random.Random | None = None,
    frame_seconds: tuple[float, float] = FRAME_SECONDS,
) -> dict:
    """Move the pointer to ``end`` along a human-like path.

    Args:
        call: Awaitable ``(tool_name, arguments) -> envelope`` from a warm
            headed MCP session.
        start: Current pointer position.
        end: Target position.
        rng: Optional seeded generator.
        frame_seconds: Pacing range between frames.

    Returns:
        ``{"frames": n, "elapsed_ms": float, "path": [...], "overshoot": bool}``
    """
    import asyncio
    import time

    rng = rng or random.Random()
    points, overshoot = plan_path(start, end, rng)
    started = time.perf_counter()
    for point in points:
        await call("desktop_mouse_move", {"xy": _fmt(point)})
        await asyncio.sleep(random.uniform(*frame_seconds))
    # Settle before the caller clicks, the way a hand pauses on arrival.
    await asyncio.sleep(random.uniform(0.02, 0.05))
    return {
        "frames": len(points),
        "elapsed_ms": round((time.perf_counter() - started) * 1000.0, 1),
        "path": [_fmt(p) for p in points],
        "overshoot": overshoot,
    }


async def click(
    call: Caller,
    start: tuple[float, float],
    end: tuple[float, float],
    *,
    button: str = "left",
    count: int = 1,
    rng: random.Random | None = None,
) -> dict:
    """Move like a human, then click at the destination.

    Args:
        call: Awaitable ``(tool_name, arguments) -> envelope`` from a warm
            headed MCP session.
        start: Current pointer position.
        end: Click position.
        button: Button name understood by the engine, e.g. ``left``.
        count: Number of clicks to emit at the destination.
        rng: Optional seeded generator, for tests.

    Returns:
        ``{"move": <move stats>, "click": <engine envelope>}``
    """
    rng = rng or random.Random()
    move_stats = await move(call, start, end, rng=rng)
    envelope = await call(
        "desktop_mouse_click",
        {"xy": _fmt((float(end[0]), float(end[1]))), "button": button, "count": count},
    )
    return {"move": move_stats, "click": envelope}
