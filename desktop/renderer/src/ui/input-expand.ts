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
 * Dialog textarea expand / collapse toggle.
 *
 * Reuses the composer's control verbatim — a plain `.btn-icon` with lucide
 * `maximize-2` / `minimize-2` — and replays the composer's own unfold sequence
 * (`App.setInputExpanded` in app.ts):
 *
 *   1. pin the height we animate FROM as an inline px value,
 *   2. force a synchronous reflow so the browser has a definite "before" value,
 *   3. only THEN arm the transition and move the target.
 *
 * Step 3 is the load-bearing one.  `height` is only free to interpolate when
 * the min/max clamps are lifted for the duration of the glide — the composer
 * does this with `min-height: 0; max-height: none` on `.prompt-input.expanded`.
 * Without it, arm-and-change in the same style recalculation lets the browser
 * resolve those bounds immediately: on unfold the lower bound jumps straight to
 * the expanded height, the *used* height is pinned there from frame zero and the
 * box snaps open, while on fold the upper bound jumps down and eats the first
 * half of the shrink.
 *
 * The only differences from the composer are placement and reveal: the toggle
 * sits in the top-right corner of `.input-wrapper--dialog` and stays invisible
 * until the pointer enters that corner.
 *
 * Usage: call `attachInputExpand(overlay)` right after the dialog markup has
 * been inserted into the document.
 */

import { t } from "../features/i18n.js";
import { runFold, newFoldState, type FoldSurface } from "./input-fold.js";

/** Containers that own a multi-line textarea and therefore get the toggle. */
const WRAPPER_SELECTOR = ".input-wrapper--dialog";
const TEXTAREA_SELECTOR = "textarea.setting-rich-text";

/**
 * Inject the expand/collapse toggle into every eligible dialog text container
 * found under `root`. Idempotent: containers already carrying the toggle are
 * skipped, so re-rendering a dialog never duplicates the control.
 */
export function attachInputExpand(root: ParentNode): void {
  root.querySelectorAll<HTMLElement>(WRAPPER_SELECTOR).forEach((wrap) => {
    if (wrap.querySelector(":scope > .dialog-expand-zone")) return;
    const area = wrap.querySelector<HTMLTextAreaElement>(TEXTAREA_SELECTOR);
    if (!area) return;

    wrap.classList.add("has-expand");

    // The zone is absolutely positioned (top-right of the corner it reveals),
    // so it anchors to the nearest positioned ancestor.  First-party dialogs
    // happen to have one that lines up visually, but the same markup inside a
    // plugin's card resolves to the CARD as the anchor — the toggle then lands
    // on the card header instead of the textarea's corner.  Pin the anchor to
    // the wrapper itself so the control always sits in the rich-text box.
    if (window.getComputedStyle(wrap).position === "static") {
      wrap.style.position = "relative";
    }

    // Mirror the composer markup 1:1 — same classes, same icons — so the
    // control is visually indistinguishable from the one under the composer.
    const zone = document.createElement("div");
    zone.className = "dialog-expand-zone";
    zone.innerHTML = `
      <button type="button" class="btn-icon dialog-input-expand" data-i18n-title="input.expand">
        <i data-lucide="maximize-2" class="lucide expand-icon"></i>
        <i data-lucide="minimize-2" class="lucide collapse-icon" style="display:none"></i>
      </button>`;

    const btn = zone.querySelector<HTMLButtonElement>(".dialog-input-expand")!;

    const sync = (): void => {
      const expanded = wrap.classList.contains("is-expanded");
      const expandIcon = btn.querySelector<HTMLElement>(".expand-icon");
      const collapseIcon = btn.querySelector<HTMLElement>(".collapse-icon");
      if (expandIcon) expandIcon.style.display = expanded ? "none" : "";
      if (collapseIcon) collapseIcon.style.display = expanded ? "" : "none";
      const key = expanded ? "input.collapse" : "input.expand";
      btn.setAttribute("data-i18n-title", key);
      btn.title = t(key);
      btn.setAttribute("aria-label", t(key));
    };

    // One shared fold driver — identical to the home composer. This surface
    // is INLINE (no floating overlay), so it supplies no placeholder hooks;
    // only the state class and the rest-height fallback are its own.
    const surface: FoldSurface = {
      el: area,
      expandedClass: "is-expanded",
      stateTarget: wrap,
      restHeight: 0,
      state: newFoldState(),
      measureRest: () => {
        const cs = window.getComputedStyle(area);
        const restMin = Number.parseFloat(cs.minHeight) || 0;
        const prevH = area.style.height;
        area.style.height = "auto";
        const contentH = area.scrollHeight;
        area.style.height = prevH;
        return Math.max(restMin, Math.min(contentH, 300));
      },
      onSettled: () => { /* dialog auto-grow re-pins on its own input handler */ },
    };

    // The dialog's focus ring lives on the textarea itself
    // (`.setting-rich-text:focus`), while the composer's lives on its wrapper
    // (`:focus-within` — the expand button is inside it, so clicking the
    // composer's toggle can never blink the ring).  Keep focus on the textarea
    // across the click by suppressing the default mousedown focus shift, so
    // the ring here is equally steady instead of blinking off→on mid-glide.
    btn.addEventListener("mousedown", (e) => e.preventDefault());

    btn.addEventListener("click", (e) => {
      e.preventDefault();
      runFold(surface, !wrap.classList.contains("is-expanded"));
      sync();
      area.focus();
    });

    wrap.appendChild(zone);
    sync();

    if (typeof (window as any).lucide !== "undefined") {
      (window as any).lucide.createIcons({ root: zone });
    }
  });
}
