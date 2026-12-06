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
 * The single JS entry point for UI motion.
 *
 * JavaScript only toggles classes — every duration, easing curve, travel
 * distance and keyframe lives in `design-system.css`'s motion scale.  No
 * module may write an inline `transition`, `animation` or timing value.
 *
 * Scenes are chosen by what is happening, not by how long it should feel:
 *   micro    hover / press / toggle feedback
 *   enter    content appearing (panels, dialogs, plugin fragments)
 *   exit     content leaving
 *   slide    a full-area view travelling over another
 *   collapse any height-changing expandable surface
 *
 * Enter/exit animate opacity + transform only (compositor-friendly), while
 * collapse uses `grid-template-rows: 1fr → 0fr` instead of a guessed
 * `max-height`, so no JS measurement, layout thrash or snap-open exists.
 */

export type MotionScene = "micro" | "enter" | "exit" | "slide" | "collapse";

const SCENES: readonly MotionScene[] = ["micro", "enter", "exit", "slide", "collapse"];

export function motionClass(scene: MotionScene): string {
  return `ea-motion-${scene}`;
}

export function prefersReducedMotion(): boolean {
  try {
    return typeof window !== "undefined"
      && typeof window.matchMedia === "function"
      && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  } catch {
    return false;
  }
}

/** Apply one scene, removing every other scene class first. */
export function applyMotion(el: Element, scene: MotionScene, restart = false): void {
  if (!el) return;
  for (const s of SCENES) el.classList.remove(motionClass(s));
  if (restart) void (el as HTMLElement).offsetWidth; // restart the animation
  el.classList.add(motionClass(scene));
}

export function clearMotion(el: Element): void {
  if (!el) return;
  for (const s of SCENES) el.classList.remove(motionClass(s));
}

/**
 * Replace a container's content and play the standard enter scene.  The
 * caller owns escaping; this only orchestrates the transition.
 */
export function swapContent(host: HTMLElement, html: string, scene: MotionScene = "enter"): void {
  if (!host) return;
  host.innerHTML = html;
  applyMotion(host, scene, true);
}

/** Axis a collapse surface folds along: rows (default, top↔bottom) or
 *  columns (left↔right). Both share the SAME animation in design-system.css. */
export type CollapseAxis = "block" | "inline";

/**
 * Prepare an expandable surface for the shared collapse scene.  Idempotent:
 * existing markup keeps its own children, only an inner clipping wrapper is
 * added once.  `axis` selects the same grid fold on rows or on columns —
 * there is still exactly ONE animation definition behind both.
 */
export function prepareCollapse(host: HTMLElement, axis: CollapseAxis = "block"): void {
  if (!host) return;
  if (!host.querySelector(":scope > .ea-collapse-inner")) {
    const inner = document.createElement("div");
    inner.className = "ea-collapse-inner";
    while (host.firstChild) inner.appendChild(host.firstChild);
    host.appendChild(inner);
  }
  host.classList.add(axis === "inline" ? "ea-collapse--inline" : "ea-collapse");
}

/** Fold/unfold a surface along `axis` (default: block). */
export function setCollapsed(host: HTMLElement, collapsed: boolean, axis: CollapseAxis = "block"): void {
  if (!host) return;
  prepareCollapse(host, axis);
  host.classList.toggle("is-collapsed", collapsed);
  host.setAttribute("aria-hidden", String(collapsed));
}
