/**
 * Copyright © 2025-2026 Wenze Wei. All Rights Reserved.
 *
 * This file is part of Encre Agent.
 * The Encre Agent project belongs to the Dunimd Team.
 *
 * Licensed under the Apache License, Version 2.0 (the "License");
 * You may not use this file except in compliance with the License.
 * You may obtain a copy of the License at
 *
 *     http://www.apache.org/licenses/LICENSE-2.0
 *
 * Unless required by applicable law or agreed to in writing, software
 * distributed under the License is distributed on an "AS IS" BASIS,
 * WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
 * See the License for the specific language governing permissions and
 * limitations under the License.
 *
 * DISCLAIMER: Users must comply with applicable AI regulations.
 * Non-compliance may result in service termination or legal liability.
 */

/**
 * One render scheduler for every surface in the renderer.
 *
 * Surfaces register a keyed render closure instead of running their own
 * requestAnimationFrame loop or painting synchronously from a state handler.
 * Within one frame:
 *
 *   - multiple requests for the same key collapse into one call (latest
 *     closure, first position),
 *   - surfaces run in a fixed priority order, so the chat always paints
 *     before the sidebar, panels and menus,
 *   - a surface that throws cannot stop the remaining surfaces.
 *
 * This is what stops a burst of backend frames from re-rendering the same
 * panel several times in one tick, and keeps a heavy surface from interleaving
 * arbitrarily with the rest of the UI.
 */

import { reportUiFault } from "./ui_boundary.js";
import { noteMotionLoad } from "./motion.js";

interface PendingRender {
  fn: () => void;
  priority: number;
  order: number;
}

const pending = new Map<string, PendingRender>();
let scheduled = 0;
let flushing = false;
let orderSeq = 0;
let lastSlowReport = 0;
let cooldownTimer = 0;
let forceFlush = false;

/**
 * Per-surface render pacing. A render that took >=24ms earns a cooldown
 * (2x its own duration, capped at 120ms) during which scheduled repaints
 * of that surface are collapsed into one at cooldown end. This is what
 * keeps a heavy surface from running at a 100% duty cycle while data
 * streams in: the frame still paints at full speed, but the thread gets
 * real gaps back for input, scrolling and the compositor. Forced paints
 * (runScheduledRenderNow / flushScheduledRenders) ignore the cooldown.
 */
const cooldownUntil = new Map<string, number>();
const COOLDOWN_MIN_MS = 24;
const COOLDOWN_CAP_MS = 120;

/**
 * Surfaces exempt from the cooldown pacing: the chat's structural paint must
 * never be pushed to a later frame. A deferred structural render is exactly
 * what reads as "the chat froze / went blank": a session switch clears the
 * tape and the follow-up paint would wait out up to COOLDOWN_CAP_MS before
 * the new transcript appears. Coalescing (one render per key per frame) is
 * enough pacing for this surface; the stream branch — the one that actually
 * runs at a 100% duty cycle while text arrives — keeps its cooldown.
 */
const COOLDOWN_EXEMPT = new Set<string>(["chat"]);

/** Priorities: lower runs first. */
export const RENDER_PRIORITY = {
  chat: 10,
  sidebar: 20,
  stream: 25,
  panel: 30,
  tools: 40,
  market: 50,
  automation: 60,
  decoration: 70,
} as const;

/**
 * The render branch table: the one place every surface is declared.
 *
 * All frontend rendering goes through this scheduler, split into branches by
 * purpose and cost. Branches share one priority order, one frame budget, one
 * keyed-coalescing rule, one cooldown rule and one fault boundary; what
 * differs per branch is only its position in that order:
 *
 *   chat        structural transcript paint (full render / tail append)
 *   sidebar     session list patches
 *   stream      incremental streaming text/tool updates — deliberately AFTER
 *               sidebar/panels so one long markdown parse can never starve
 *               the rest of the UI
 *   panel       info/settings/search panels
 *   tools       tool panels
 *   market      plugin market
 *   automation  automation view
 *   decoration  post-render decoration (icons/media/scroll pinning)
 */
export const RENDER_BRANCHES = {
  chat: { priority: RENDER_PRIORITY.chat },
  sidebar: { priority: RENDER_PRIORITY.sidebar },
  stream: { priority: RENDER_PRIORITY.stream },
  panel: { priority: RENDER_PRIORITY.panel },
  tools: { priority: RENDER_PRIORITY.tools },
  market: { priority: RENDER_PRIORITY.market },
  automation: { priority: RENDER_PRIORITY.automation },
  decoration: { priority: RENDER_PRIORITY.decoration },
} as const;

export type RenderBranchKey = keyof typeof RENDER_BRANCHES;

/** Schedule a render on a declared branch (its priority comes from the table). */
export function scheduleBranch(branch: RenderBranchKey, fn: () => void): void {
  scheduleRender(branch, fn, RENDER_BRANCHES[branch].priority);
}

/**
 * Run one phase of a branch under the shared fault boundary.
 *
 * A branch is one task for the scheduler; phases are the steps inside it
 * (build HTML, swap DOM, hydrate icons, restore scroll, …). Isolating each
 * phase means a failure in, say, markdown parsing cannot skip the scroll
 * restoration or abort the rest of the branch — and the fault panel reports
 * exactly which branch/phase failed.
 */
export function runRenderPhase(branch: string, phase: string, fn: () => void): void {
  try {
    fn();
  } catch (e) {
    reportUiFault(`render:${branch}`, phase, e);
  }
}

/**
 * Queue a keyed render for the next animation frame.
 *
 * @param key Stable surface key (one render per key per frame).
 * @param fn Render closure evaluated at paint time against current state.
 * @param priority Lower values run first.
 */
export function scheduleRender(key: string, fn: () => void, priority = 50): void {
  const existing = pending.get(key);
  if (existing) {
    // Keep the original ordering slot; use the newest state reader.
    existing.fn = fn;
    existing.priority = priority;
  } else {
    pending.set(key, { fn, priority, order: orderSeq++ });
  }
  if (scheduled || flushing) return;
  const until = COOLDOWN_EXEMPT.has(key) ? 0 : (cooldownUntil.get(key) ?? 0);
  const delay = until - performance.now();
  if (delay > 0) scheduleCooldownFlush(delay);
  else scheduled = requestAnimationFrame(flush);
}

/** Bring the (cooling) surface back at cooldown end — one timer total. */
function scheduleCooldownFlush(delayMs: number): void {
  if (cooldownTimer || scheduled || flushing) return;
  cooldownTimer = window.setTimeout(() => {
    cooldownTimer = 0;
    if (pending.size > 0 && !scheduled && !flushing) {
      scheduled = requestAnimationFrame(flush);
    }
  }, Math.ceil(delayMs));
}

/** Drop a queued render for one key (e.g. a forced synchronous repaint). */
export function cancelScheduledRender(key: string): void {
  pending.delete(key);
}

/**
 * Run one keyed render immediately through the same boundary as a frame
 * flush, discarding any queued version of that key. Used by structural
 * actions that must be visible before the next statement (session switch,
 * opening a menu, starting a progress animation).
 */
export function runScheduledRenderNow(key: string, fn: () => void, priority = 50): void {
  pending.delete(key);
  void priority;
  try {
    fn();
  } catch (e) {
    reportUiFault("surface", key, e);
  }
}

/** Run every queued render now (used only where a synchronous paint is required). */
export function flushScheduledRenders(): void {
  if (scheduled) {
    cancelAnimationFrame(scheduled);
    scheduled = 0;
  }
  forceFlush = true;
  try {
    flush();
  } finally {
    forceFlush = false;
  }
}

/** Frame budget for one flush. Boot coalesces many surfaces into one pass;
 *  slicing keeps that pass from turning into one long frame. */
const FRAME_BUDGET_MS = 12;

function flush(): void {
  scheduled = 0;
  if (flushing) return;
  flushing = true;
  const started = performance.now();
  const batch = Array.from(pending.entries()).sort(
    (a, b) => a[1].priority - b[1].priority || a[1].order - b[1].order,
  );
  pending.clear();
  let surfaces = 0;
  for (let i = 0; i < batch.length; i++) {
    const [key, task] = batch[i];
    // Pacing: a cooling surface is re-queued for its cooldown end instead of
    // running back-to-back with the render that earned the cooldown. Exempt
    // surfaces (the chat's structural paint) always run this frame.
    const until = cooldownUntil.get(key) ?? 0;
    if (!forceFlush && !COOLDOWN_EXEMPT.has(key) && performance.now() < until) {
      pending.set(key, task);
      continue;
    }
    const taskStarted = performance.now();
    try {
      task.fn();
    } catch (e) {
      // One broken surface must not stop the others in this frame.
      reportUiFault("surface", key, e);
    }
    const taskMs = performance.now() - taskStarted;
    if (taskMs >= COOLDOWN_MIN_MS) {
      cooldownUntil.set(key, performance.now() + Math.min(taskMs * 2, COOLDOWN_CAP_MS));
    } else {
      cooldownUntil.delete(key);
    }
    surfaces++;
    // Time-slice: park the remaining (lower-priority) surfaces on the next
    // frame instead of building one giant startup frame.
    if (i < batch.length - 1 && performance.now() - started >= FRAME_BUDGET_MS) {
      for (let j = i + 1; j < batch.length; j++) pending.set(batch[j][0], batch[j][1]);
      break;
    }
  }
  flushing = false;
  const elapsed = performance.now() - started;
  // Slow flushes are main-thread saturation samples: the motion policy uses
  // them (together with the long-task observer) to drop animation levels
  // while a surface cannot keep up.
  if (elapsed >= 16) noteMotionLoad(elapsed);
  if (elapsed >= 50 && performance.now() - lastSlowReport > 1000) {
    lastSlowReport = performance.now();
    console.warn(
      `[perf] render flush ${Math.round(elapsed)}ms surfaces=${batch.slice(0, surfaces).map(([k]) => k).join(",")}`,
    );
  }
  if (pending.size > 0 && !scheduled) {
    const now = performance.now();
    let ready = false;
    let earliest = Infinity;
    for (const [key] of pending) {
      if (COOLDOWN_EXEMPT.has(key)) {
        ready = true;
        break;
      }
      const until = cooldownUntil.get(key) ?? 0;
      if (until <= now) {
        ready = true;
        break;
      }
      earliest = Math.min(earliest, until);
    }
    if (ready) scheduled = requestAnimationFrame(flush);
    else if (Number.isFinite(earliest)) scheduleCooldownFlush(earliest - now);
  }
}
