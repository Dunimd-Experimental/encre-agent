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
 * Plugin slot & contribution runtime.
 *
 * First-party render sites import this facade whenever they admit a plugin
 * override. The contract, the override registry and the rendering engine
 * each have a single owner:
 *   - plugin_sdk/contract.ts    : pure data contract (slot ids, kind list, RPC
 *     names, class aliases, location kinds), mirrored into the distributable SDK.
 *   - core/ui_slots.ts          : single-winner override registry + guarded engine.
 *   - core/plugin_locations.ts  : additive location registry + anchor discovery.
 *   - this file                 : typed facade over both, plus the named
 *     contribution-kind constants used by the renderer.
 */

import {
  PLUGIN_SLOTS,
  PLUGIN_CONTRIBUTION_KINDS,
  PLUGIN_LOCATION_KINDS,
  type PluginSlotId,
  type PluginContributionKind,
  type PluginLocationKind,
} from "./contract.js";
import { renderSlot } from "../core/ui_slots.js";
import { renderLocationsHtml } from "../core/plugin_locations.js";

export {
  PLUGIN_SLOTS,
  PLUGIN_CONTRIBUTION_KINDS,
  PLUGIN_LOCATION_KINDS,
  type PluginSlotId,
  type PluginContributionKind,
  type PluginLocationKind,
} from "./contract.js";

/** Named contribution kinds — same wire values, one place to spell them. */
export const CONTRIBUTION_KIND = {
  theme: "theme",
  settings: "settings",
  contextMenu: "context_menu",
  searchMode: "search_mode",
  uiOverride: "ui_override",
  jsModule: "js_module",
} as const;

// Compile-time drift guard: if contract.ts adds/removes a kind, or a value
// here is mistyped, this object no longer matches and the type check fails.
const _kindCoverage: Record<PluginContributionKind, true> = {
  [CONTRIBUTION_KIND.theme]: true,
  [CONTRIBUTION_KIND.settings]: true,
  [CONTRIBUTION_KIND.contextMenu]: true,
  [CONTRIBUTION_KIND.searchMode]: true,
  [CONTRIBUTION_KIND.uiOverride]: true,
  [CONTRIBUTION_KIND.jsModule]: true,
};
void _kindCoverage;

const _KIND_SET: ReadonlySet<string> = new Set<string>(PLUGIN_CONTRIBUTION_KINDS);
const _LOCATION_KIND_SET: ReadonlySet<string> = new Set<string>(PLUGIN_LOCATION_KINDS);

/** Runtime validation for backend-supplied contribution kinds. */
export function isPluginContributionKind(value: unknown): value is PluginContributionKind {
  return typeof value === "string" && _KIND_SET.has(value);
}

/** Runtime validation for backend-supplied location kinds. */
export function isPluginLocationKind(value: unknown): value is PluginLocationKind {
  return typeof value === "string" && _LOCATION_KIND_SET.has(value);
}

/**
 * Renders one first-party slot through the guarded override engine, then
 * appends every plugin fragment registered at that same anchor.
 *
 * `id` is constrained to the declared slot ids, so a typo can no longer
 * silently create an override point that never fires.  With an empty
 * location registry the appended string is empty, so behaviour is exactly
 * `renderSlot(id, ctx, fallback)` for existing plugins.
 */
export function renderPluginSlot(
  id: PluginSlotId,
  ctx: Record<string, unknown>,
  fallback: () => string,
): string {
  return renderSlot(id, ctx, fallback) + renderLocationsHtml(id, ctx);
}
