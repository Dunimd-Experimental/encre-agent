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
 * Safe JSON parsing for renderer payloads.
 *
 * The helpers return a fallback for nullish, empty or malformed input.
 * Callers that must propagate a parse error keep a bare `JSON.parse`; that
 * is a semantic requirement, not a second parsing implementation.
 */

/** Parse, returning `fallback` for nullish/empty/malformed input. */
export function parseJson<T>(raw: string | null | undefined, fallback: T): T {
  if (raw === null || raw === undefined || raw === "") return fallback;
  try {
    return JSON.parse(raw) as T;
  } catch {
    return fallback;
  }
}

/** Parse, returning null for nullish/empty/malformed input. */
export function tryParseJson<T>(raw: string | null | undefined): T | null {
  return parseJson<T | null>(raw, null);
}

/** Parse an array, returning an empty array for anything else. */
export function parseJsonArray<T>(raw: string | null | undefined): T[] {
  const value = tryParseJson<unknown>(raw);
  return Array.isArray(value) ? (value as T[]) : [];
}

/** Parse a plain object, returning an empty object for anything else. */
export function parseJsonObject<T extends Record<string, unknown>>(raw: string | null | undefined): T {
  const value = tryParseJson<unknown>(raw);
  return value !== null && typeof value === "object" && !Array.isArray(value) ? (value as T) : ({} as T);
}

/** JSON-based structured clone; returns the original value if stringify fails. */
export function cloneJson<T>(value: T): T {
  try {
    return JSON.parse(JSON.stringify(value)) as T;
  } catch {
    return value;
  }
}

/** Stringify without ever throwing (circular refs / BigInt fall back to ""). */
export function stringifySafe(value: unknown): string {
  try {
    return JSON.stringify(value) ?? "";
  } catch {
    return "";
  }
}
