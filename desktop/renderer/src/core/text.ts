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
 * Shared text → HTML helpers. One implementation for the whole renderer:
 * every surface interpolates untrusted strings into markup through these,
 * so escaping behaviour cannot drift between views.
 */

/**
 * Escape a value for interpolation into HTML text content or attributes.
 * @param value Value to stringify and escape; nullish becomes an empty string.
 * @returns Escaped string safe for HTML text nodes and quoted attributes.
 */
export function escapeHtml(value: unknown): string {
  return String(value ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

/**
 * 4-replacement variant (& < > ") for HTML attributes. Unlike `escapeHtml`
 * it leaves single quotes literal; use it wherever that exact byte sequence
 * is required.
 * @param value Value to stringify and escape; nullish becomes an empty string.
 * @returns String with `&`, `<`, `>` and `"` escaped, single quotes intact.
 */
export function escapeAttr(value: unknown): string {
  return String(value ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

/**
 * Text-node-only escaping (& < >). Produces the same output as assigning the
 * string to a DOM text node and reading back `innerHTML`, without allocating
 * a DOM node.
 * @param value Value to stringify and escape; nullish becomes an empty string.
 * @returns String with only `&`, `<` and `>` escaped.
 */
export function escapeText(value: unknown): string {
  return String(value ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;");
}

/**
 * Attribute value that only needs double quotes neutralised.
 * @param value Value to stringify and escape; nullish becomes an empty string.
 * @returns String with only `"` escaped as `&quot;`.
 */
export function escapeQuotes(value: unknown): string {
  return String(value ?? "").replace(/"/g, "&quot;");
}
