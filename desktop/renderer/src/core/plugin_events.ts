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
 * Plugin lifecycle event names and their single dispatch helpers.
 *
 * Deliberately dependency-free: the contribution registry, the JS runtime and
 * the iframe host live in different modules and import each other, so the
 * event contract must not sit inside any of them. Every dispatch goes through
 * a helper here, which declares each event name exactly once and gives the
 * render scheduler one place to coalesce notifications.
 *
 * Values are unchanged wire/DOM strings — listeners that still spell the
 * literal keep working.
 */

export const CONTRIBUTIONS_CHANGED = "encre-contributions-changed";
export const TOOL_META_UPDATED = "encre-tool-meta-updated";

/** Announce that the contribution set (or a dynamic slot) changed. */
export function notifyContributionsChanged(): void {
  window.dispatchEvent(new CustomEvent(CONTRIBUTIONS_CHANGED));
}

/** Announce that the tool-UI catalog arrived and already-rendered cards restyle. */
export function notifyToolMetaUpdated(): void {
  window.dispatchEvent(new CustomEvent(TOOL_META_UPDATED));
}
