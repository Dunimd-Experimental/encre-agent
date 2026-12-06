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
 * One renderer for EVERY first-party UI control.
 *
 * The templates live in `plugin_sdk/contract.ts` (mirrored into the
 * distributable SDK), so the host and a plugin always build the same
 * fragment.  Tokens are substituted verbatim — callers escape their own
 * values, exactly like the container helpers did.  Omitting the optional
 * tokens keeps the untouched first-party markup; passing `extraCls`, `attrs`,
 * `extra` or `style` is the supported way to restyle or extend a control.
 */

import { EA_UI_WIDGETS } from "../plugin_sdk/contract.js";

export type WidgetProps = Record<string, unknown>;

/**
 * The SDK control vocabulary is the short widget name ONLY (`card`, `row`,
 * `switch`, …).  `ea-ui-*` names are CSS class aliases for contributed HTML
 * templates, not control identifiers — the two are deliberately not
 * interchangeable, so a plugin has exactly one name to remember when it
 * calls a control.
 */
export function renderWidget(name: string, props: WidgetProps = {}): string {
  const spec = EA_UI_WIDGETS[name];
  if (!spec) throw new Error(`ea-ui: unknown widget '${name}'`);
  return spec.tpl.replace(/\{([a-zA-Z0-9_]+)\}/g, (_match, token: string) => {
    const value = props[token];
    return value === undefined || value === null ? "" : String(value);
  });
}

export function widgetNames(): string[] {
  return Object.keys(EA_UI_WIDGETS);
}

export function hasWidget(name: string): boolean {
  return Object.prototype.hasOwnProperty.call(EA_UI_WIDGETS, name);
}

/** Escape a value before putting it into a template token. */
export function widgetText(value: unknown): string {
  return String(value ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

/** Turn `{ key: value }` into a verbatim attribute string. */
export function widgetAttrs(attrs: Record<string, unknown> = {}): string {
  return Object.entries(attrs)
    .filter(([, v]) => v !== undefined && v !== null && v !== false)
    .map(([k, v]) => ` ${k}${v === true ? "" : `="${widgetText(v)}"`}`)
    .join("");
}

/** Class-name helper: base plus any custom classes, leading space included. */
export function widgetExtraCls(extra: unknown): string {
  return extra ? ` ${String(extra).trim()}` : "";
}
