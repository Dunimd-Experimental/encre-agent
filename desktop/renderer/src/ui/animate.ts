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

// ─────────────────────────────────────────────────────────────────────────────
// Surface lifecycle — the JS counterpart of `ui/motion.ts`.
//
// The renderer owns one motion scale (`design-system.css`) and one pair of
// keyframes (`ea-motion-in` / `ea-motion-out`). This module only orchestrates
// the show/hide *sequence*; it never defines a duration, curve or keyframe:
//
//   hideAnimated   surface is `.hidden`-toggled  (menus, dropdowns, panels)
//   showAnimated   …and has to come back later
//   removeAnimated surface is detached instead  (dialogs, toast overlays)
//
// Keeping all three together matters: the show path has to cancel an exit that
// is still running, otherwise a surface that is closed and immediately
// re-opened finishes fading *out* at the new position before the enter motion
// replays — it reads as the menu sticking or flashing.
//
// The fallback timer is deliberately short: every exit uses `--motion-exit`
// (0.12s), so a long fallback holds the `.closing` marker long after the
// animation has finished, making a view switch feel like it paused before the
// new surface takes the slot.
// ─────────────────────────────────────────────────────────────────────────────

/** Per-element hide sequence, so a stale `finish()` from an interrupted exit
 * can never strip the `.closing` marker belonging to a newer one. */
const _hideSeq = new WeakMap<Element, number>();

/** Fallback for a missing `animationend` (reduced-motion, detached nodes). */
const EXIT_FALLBACK_MS = 200;

/**
 * Hide a floating surface with the unified exit animation.
 *
 * `.closing` is applied together with `.hidden`: the surface becomes logically
 * hidden at once (every caller — including a re-open — sees it as closed)
 * while the `.closing` `display` override in styles.css keeps it painted so
 * the keyframes can actually run. When the animation ends (or the fallback
 * fires) `.closing` is dropped and `.hidden` stays, i.e. `display: none`.
 *
 * Re-opening has to go through {@link showAnimated}, which drops both markers
 * so the enter motion replays instead of leaving the surface blank.
 */
export function hideAnimated(el: Element | null | undefined): void {
  if (!el || el.classList.contains("hidden")) return;
  if (el.classList.contains("closing")) {
    // Shown again mid-exit and now being hidden: the in-flight finish() from
    // that exit still owns `.closing`, so only the logical state has to be
    // restored — it will clean the marker up when it runs.
    el.classList.add("hidden");
    return;
  }
  const seq = (_hideSeq.get(el) ?? 0) + 1;
  _hideSeq.set(el, seq);
  el.classList.add("closing");
  el.classList.add("hidden");
  let done = false;
  const finish = (ev?: Event): void => {
    if (done) return;
    if (ev && ev.target !== el) return; // a child element's animation bubbled up
    done = true;
    el.removeEventListener("animationend", finish);
    window.clearTimeout(timer);
    if ((_hideSeq.get(el) ?? 0) !== seq) return; // a newer hide took over
    el.classList.remove("closing");
  };
  const timer = window.setTimeout(finish, EXIT_FALLBACK_MS);
  el.addEventListener("animationend", finish);
}

/**
 * Show a floating surface, cancelling any exit that is still in flight.
 *
 * Drop-in replacement for `el.classList.remove("hidden")` at every show site
 * of an animated surface.
 */
export function showAnimated(el: Element | null | undefined): void {
  if (!el) return;
  el.classList.remove("closing");
  el.classList.remove("hidden");
}

/**
 * Detach a surface from the DOM *after* the exit animation instead of yanking
 * it out mid-frame (dialogs and toast overlays are removed, not `.hidden`-
 * toggled). `onRemoved` runs exactly once, once the node is gone.
 *
 * `cls` names the class whose CSS rule plays the exit — most surfaces use the
 * shared `.closing`; `.encre-dialog-overlay` keeps its pre-existing
 * `.encre-dialog-dismissing` rule. Calling this twice for the same element is
 * a no-op, so the first dismissal wins and a later one cannot double-resolve.
 */
export function removeAnimated(
  el: HTMLElement | null | undefined,
  onRemoved?: () => void,
  cls = "closing",
): void {
  if (!el || el.classList.contains(cls)) return;
  el.classList.add(cls);
  let done = false;
  const finish = (ev?: Event): void => {
    if (done) return;
    if (ev && ev.target !== el) return;
    done = true;
    el.removeEventListener("animationend", finish);
    window.clearTimeout(timer);
    el.remove();
    onRemoved?.();
  };
  const timer = window.setTimeout(finish, EXIT_FALLBACK_MS);
  el.addEventListener("animationend", finish);
}

/** Per-element show/hide sequence for whole-slot sub-views. */
const _viewExitSeq = new WeakMap<Element, number>();

/**
 * Show/hide a whole-slot sub-view (`#settings-view`, `#child-view`, …).
 *
 * View switches are instant by design: no enter/exit animation and no
 * fallback timer. Animating a full-slot panel
 * relayouts the entire app shell every frame — that is the visible hitch
 * users read as "the switch stutters". One synchronous class swap is always
 * smooth, so the view layer opts out of the motion scale entirely.
 *
 * `#settings-view` keeps `.hidden` permanently and is displayed purely by
 * `#app.settings-mode`, so `showViewAnimated(…, false)` there only drops the
 * marker without clearing `.hidden`.
 */
export function hideViewAnimated(el: Element | null | undefined): void {
  if (!el) return;
  _viewExitSeq.set(el, (_viewExitSeq.get(el) ?? 0) + 1);
  el.classList.add("hidden");
}

export function showViewAnimated(el: Element | null | undefined, removeHidden = true): void {
  if (!el) return;
  _viewExitSeq.set(el, (_viewExitSeq.get(el) ?? 0) + 1);
  if (removeHidden) el.classList.remove("hidden");
}
