/**
 * Copyright © 2025-2026 Wenze Wei. All Rights Reserved.
 *
 * This file is part of Encre Agent.
 * The Encre Agent project belongs to the Dunimd Team.
 *
 * Licensed under the Apache License, Version 2.0 (the "License");
 * you may not use this file except in compliance with the License.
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
 * The ONE height-fold driver for every expandable text surface.
 *
 * The home composer and the dialog rich-text box are the SAME container: a
 * text surface folding between a resting height and a fixed expanded height.
 * The only difference is that the home composer FLOATS (`position:absolute`
 * + a padding-bottom placeholder) so it cannot push the transcript above it.
 * That is a parameter here — `onBeforeExpand` / `onSettled` — not a second
 * implementation of the fold.
 *
 * Owned here (identical for both): capture the exact collapsed height, pin the
 * animated-from height + one reflow, flip the state class, write the target,
 * settle on the height transition's own `transitionend`, and mute measurement
 * writes so no second glide stacks. All timing lives in design-system.css.
 */

/** Surface geometry + the few surface-specific hooks. */
export interface FoldSurface {
  /** Element whose height animates (textarea / contenteditable). */
  el: HTMLElement;
  /** Class marking the expanded state. */
  expandedClass: string;
  /** Element carrying `expandedClass` (defaults to `el`). */
  stateTarget?: HTMLElement;
  /** Exact collapsed height, captured by the driver before first unfold.
   *  Callers read this back to persist across re-renders; 0 = not captured. */
  restHeight: number;
  /** Fallback measurement when `restHeight` is 0 (never under expanded CSS). */
  measureRest: () => number;
  /** Floating surfaces: write the padding placeholder BEFORE leaving flow.
   *  Inline surfaces simply omit this. */
  onBeforeExpand?: () => void;
  /** Per-surface settle hook. Floating surfaces hand their overlay back to
   *  the flow here once the fold is actually done. */
  onSettled?: (expanded: boolean) => void;
  /** Timer/listener state owned by the caller (survives re-renders). */
  state: FoldState;
}

export interface FoldState {
  /** Fallback timer; 0 when no fold is pending. */
  fallback: number;
  /** The live `transitionend` listener, so a new fold can detach it. */
  onEnd: ((ev: TransitionEvent) => void) | null;
  /** The live `transitioncancel` listener. A cancelled glide must settle
   *  immediately — waiting out the fallback is what reads as the fold
   *  freezing mid-way for hundreds of ms before snapping shut. */
  onCancel: ((ev: TransitionEvent) => void) | null;
}

/** New fold state handle. */
export function newFoldState(): FoldState {
  return { fallback: 0, onEnd: null, onCancel: null };
}

/** Safety net after the real `transitionend`; must outlast `--duration-slow`
 *  (0.28s). Not the primary trigger — just covers a skipped event. */
const FOLD_FALLBACK_MS = 700;
/** Mute class from design-system.css — no transition for measurement frames. */
const MUTE = "ea-fold-no-anim";
/** Glide class: lifts the min/max clamps for the WHOLE user-driven glide.
 *  Without it the base clamps re-arm the moment the state class flips, and a
 *  `none → Npx` max-height change steps discretely at the halfway mark — the
 *  visible box runs to the middle, freezes pinned at the clamp, then snaps.
 *  Not a second animation; it only keeps the ONE transition unobstructed from
 *  end to end. */
const GLIDE = "ea-fold-glide";

/** Detach a pending fold's listener/timer without firing its settle hook. */
function abort(surface: FoldSurface): void {
  const { el, state } = surface;
  window.clearTimeout(state.fallback);
  state.fallback = 0;
  if (state.onEnd) {
    el.removeEventListener("transitionend", state.onEnd);
    state.onEnd = null;
  }
  if (state.onCancel) {
    el.removeEventListener("transitioncancel", state.onCancel);
    state.onCancel = null;
  }
}

/**
 * Drive a fold to `expanded`. The transition itself comes from the ONE source
 * in design-system.css; this only sequences class / height writes and settles
 * on `transitionend`, identically for floating and inline surfaces.
 */
export function runFold(surface: FoldSurface, expanded: boolean, animate = true): void {
  const { el, state } = surface;
  const target = surface.stateTarget ?? el;
  const wasExpanded = target.classList.contains(surface.expandedClass);
  if (wasExpanded === expanded && state.fallback === 0) return;

  abort(surface);

  if (expanded) {
    surface.restHeight = el.getBoundingClientRect().height;
    surface.onBeforeExpand?.();          // placeholder written BEFORE leaving flow
    // Lift the clamps for the WHOLE unfold too: the expanded rules carry
    // min-height:0 / max-height:none, but the transition TO them runs while
    // the base clamps (e.g. max-height:121px) are back in force — and that
    // `none → 121px` change steps discretely at the halfway mark, pinning the
    // rising box at the clamp mid-glide before it snaps past.
    el.classList.add(GLIDE);
    target.classList.add(surface.expandedClass);
    el.style.height = "";                // let CSS supply the fixed expanded height
    surface.onSettled?.(true);
    // Drop the lift once the unfold settles — the expanded state keeps the
    // clamps lifted itself, so removal then is geometry-neutral. The fallback
    // timer must NOT drop GLIDE: if the event was skipped, the box may still
    // be gliding/expanded where the clamps have to stay lifted; the next fold
    // re-manages the class either way.
    state.onEnd = (ev: TransitionEvent): void => {
      if (ev.target === el && ev.propertyName === "height") {
        abort(surface);
        el.classList.remove(GLIDE);
      }
    };
    el.addEventListener("transitionend", state.onEnd);
    state.fallback = window.setTimeout(() => abort(surface), FOLD_FALLBACK_MS);
    return;
  }

  const collapsed = surface.restHeight > 0 ? surface.restHeight : surface.measureRest();
  surface.restHeight = 0;
  const startH = el.getBoundingClientRect().height;

  if (!animate) {
    // Instant collapse (programmatic send / queue / steer): land synchronously
    // under the mute — no glide, no listeners, no lingering lift.
    el.classList.add(MUTE, GLIDE);
    target.classList.remove(surface.expandedClass);
    el.style.height = `${collapsed}px`;
    void el.offsetHeight;
    el.classList.remove(MUTE, GLIDE);
    return;
  }

  // Mute the pin, commit a definite start height, then move to the target —
  // both endpoints are lengths so `height` can interpolate. GLIDE lifts the
  // min/max clamps for the WHOLE glide: with the state class gone the base
  // clamps (max-height:121px) re-arm mid-transition, and since `none → 121px`
  // steps discretely at the halfway mark, the falling box runs smoothly to
  // the middle, freezes pinned at the clamp, then snaps — exactly the
  // reported stutter. With the lift, height is the only moving value and the
  // clamps re-arm only at settle, where the rest height sits inside them.
  el.classList.add(MUTE, GLIDE);
  el.style.height = `${startH}px`;
  void el.offsetHeight;
  el.classList.remove(MUTE);
  target.classList.remove(surface.expandedClass);
  el.style.height = `${collapsed}px`;

  let settled = false;
  const startedAt = performance.now();
  // Frame-rate probe: the fold is a layout animation driven by rAF. Sampling
  // the real frame intervals turns "it stutters" into numbers — long average
  // intervals mean the compositor/main thread starved mid-glide, even when
  // `transitionend` itself arrives on time (which is why timing logs alone
  // showed nothing).
  const frameDeltas: number[] = [];
  let lastFrame = startedAt;
  const tick = (): void => {
    const now = performance.now();
    frameDeltas.push(now - lastFrame);
    lastFrame = now;
    if (!settled) requestAnimationFrame(tick);
  };
  requestAnimationFrame(tick);
  const finish = (reached: boolean, why: string): void => {
    if (settled) return;
    settled = true;
    abort(surface);
    // The glide is over either way: hand the clamps back. On the normal end
    // the rest height sits inside them, so this is geometry-neutral; on a cut
    // short glide MUTE below keeps the pin silent.
    el.classList.remove(GLIDE);
    if (!reached) {
      // The glide was cut short (cancelled / skipped event): land on the
      // target instantly under the mute, then restore motion next frame.
      el.classList.add(MUTE);
      el.style.height = `${collapsed}px`;
    }
    const elapsed = Math.round(performance.now() - startedAt);
    const avg = frameDeltas.length > 1
      ? frameDeltas.slice(1).reduce((a, b) => a + b, 0) / (frameDeltas.length - 1)
      : 0;
    const worst = frameDeltas.length > 1 ? Math.max(...frameDeltas.slice(1)) : 0;
    // Normal glide ~280ms at ~60fps (avg interval ~17ms). Report when either
    // the timeline stretched (blocked main thread) or frames starved (paint
    // storm) — the two ways a fold can look frozen while its events fire.
    if (elapsed > 380 || (frameDeltas.length > 3 && avg > 25)) {
      console.warn(
        `[fold] ${why} after ${elapsed}ms (normal ~280ms, target ${collapsed}px)` +
        ` · ${frameDeltas.length} frames, avg ${avg.toFixed(1)}ms, worst ${Math.round(worst)}ms`,
      );
    }
    surface.onSettled?.(false);          // floating surfaces hand the slot back here
    if (!reached) requestAnimationFrame(() => el.classList.remove(MUTE));
  };
  state.onEnd = (ev: TransitionEvent): void => {
    if (ev.target === el && ev.propertyName === "height") finish(true, "end");
  };
  state.onCancel = (ev: TransitionEvent): void => {
    if (ev.target === el && ev.propertyName === "height") finish(false, "cancelled");
  };
  el.addEventListener("transitionend", state.onEnd);
  el.addEventListener("transitioncancel", state.onCancel);
  state.fallback = window.setTimeout(() => finish(false, "fallback"), FOLD_FALLBACK_MS);
}

/** Cancel an in-flight fold (programmatic collapse mid-glide): settle it now
 *  so the caller's flow/placeholder state is consistent before a new action. */
export function settleFold(surface: FoldSurface): void {
  if (surface.state.fallback === 0) return;
  // Detach without the settle hook, then let the caller perform its own
  // synchronous handoff —callers own flow state and know the final geometry.
  abort(surface);
}
