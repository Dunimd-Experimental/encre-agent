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
 * Plugin lifecycle — the single orchestration point for the renderer.
 *
 * Owns the call ORDER for synchronising and tearing down plugin subsystems.
 * Each subsystem still owns its own state and cleanup; nothing here
 * duplicates a registry, a worker or a container.
 *
 *   sync  : providers -> tool meta -> contributions -> tool-meta announcement
 *   reset : provider hosts -> contribution set (themes, slots, workers, pages,
 *           additive locations)
 */

import type { PluginUiSync } from "./types.js";
import { syncPluginUiProviders, resetPluginUi } from "../features/plugin_ui.js";
import { syncPluginContributions, resetPluginContributions } from "../features/plugin_contributions.js";
import { setToolMetaEntries } from "../chat/tool_meta.js";
import { notifyToolMetaUpdated } from "./plugin_events.js";
import { clearPluginSlotOverrides, clearDynamicSlotOverrides } from "./ui_slots.js";
import { clearAllLocations, removePluginLocations } from "./plugin_locations.js";
import { disposePluginSurfaces, disposePluginState } from "./plugin_surface.js";

/**
 * Apply one backend `plugin_ui_sync` frame. `setToolMetaEntries` reports
 * whether the catalog actually changed; only then do already-rendered tool
 * cards receive their restyle notification.
 */
export function syncPluginSystem(sync: PluginUiSync): void {
  syncPluginUiProviders(sync.providers || []);
  const toolMetaChanged = setToolMetaEntries(sync.tool_meta || []);
  syncPluginContributions(sync.contributions || []);
  if (toolMetaChanged) notifyToolMetaUpdated();
}

/**
 * Full teardown for a live `plugin_changed` (hot reload / enable / disable).
 * The connect-time replay of the persisted snapshot is `cached` and must NOT
 * go through here — the caller keeps that guard.
 */
export function resetPluginSystem(): void {
  resetPluginUi();
  resetPluginContributions();
  clearAllLocations();
}

/** Per-plugin teardown for the SDK. All five operations are idempotent. */
export function disposePlugin(plugin: string): void {
  if (!plugin) return;
  clearPluginSlotOverrides(plugin);
  clearDynamicSlotOverrides(plugin);
  removePluginLocations(plugin);
  disposePluginSurfaces(plugin);
  disposePluginState(plugin);
}
