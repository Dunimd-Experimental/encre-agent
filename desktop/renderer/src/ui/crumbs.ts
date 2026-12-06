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
 * Breadcrumb chips — the `session-crumb` grammar shared by the session bar's
 * sub-agent trail and any in-app drill-in page (data center, …).
 *
 * Levels render left to right: every level that carries an `onActivate`
 * becomes a clickable `.session-crumb` button (the first one also gets
 * `session-crumb-root`), the tail level without a callback renders as the
 * bold `.session-crumb-current` "you are here" span. Separators are the
 * usual `/`. Full labels land in `data-tooltip` (global tooltip); the
 * visible text is truncated to keep long names from blowing the bar out.
 *
 * A level may carry a leading lucide `icon` (the settings library shows the
 * node type); the glyph is opt-in and the text-only trails are unchanged.
 */

import { escapeAttr as esc } from "../core/text.js";
import { lucideIcon } from "./primitives.js";

export interface CrumbLevel {
  label: string;
  /** Absent = the tail "current" level (rendered non-clickable). */
  onActivate?: () => void;
  /** Optional leading lucide icon name (e.g. a library node's type glyph). */
  icon?: string;
}

/** Visible-text cap, matching the session bar's crumb truncation. */
const TRUNCATE_MAX = 18;

function truncate(s: string, max = TRUNCATE_MAX): string {
  return s.length > max ? s.slice(0, max) + "…" : s;
}

/** Replace *container*'s content with the crumb trail for *levels*. */
export function renderCrumbs(container: HTMLElement, levels: CrumbLevel[]): void {
  const html = crumbsHtml(levels);
  // A streaming sub-agent re-runs the session-bar subscriber ~12x/second.
  // Replacing innerHTML every time swaps the crumb button out from under an
  // in-flight click (mousedown lands on the old node, mouseup on the fresh
  // one -> the browser fires no click), which is why breadcrumb "back"
  // sometimes needs a second click. Unchanged markup keeps the DOM -- and
  // its listeners -- intact.
  if (container.innerHTML !== html) container.innerHTML = html;
  bindCrumbs(container, levels);
}

/** Markup for *levels* -- for callers that build a larger template string. */
export function crumbsHtml(levels: CrumbLevel[]): string {
  return levels
    .map((lvl, i) => {
      const sep = i > 0 ? `<span class="session-crumb-sep">/</span>` : "";
      const tip = ` data-tooltip="${esc(lvl.label)}"`;
      const glyph = lvl.icon ? lucideIcon(lvl.icon) : "";
      const text = esc(truncate(lvl.label));
      const node = lvl.onActivate
        ? `<button type="button" class="session-crumb${i === 0 ? " session-crumb-root" : ""}"${tip}>${glyph}${text}</button>`
        : `<span class="session-crumb-current"${tip}>${glyph}${text}</span>`;
      return sep + node;
    })
    .join("");
}

/**
 * (Re)attach the click handlers. Assigns `onclick` rather than adding a
 * listener, so calling it again after a re-render -- or on markup that was
 * already in the DOM -- replaces the handler instead of stacking a second one.
 */
export function bindCrumbs(container: HTMLElement, levels: CrumbLevel[]): void {
  const buttons = container.querySelectorAll<HTMLButtonElement>("button.session-crumb");
  let bi = 0;
  for (const lvl of levels) {
    if (!lvl.onActivate) continue;
    const btn = buttons[bi++];
    if (!btn) continue;
    btn.onclick = (ev) => {
      ev.preventDefault();
      lvl.onActivate?.();
    };
  }
}
