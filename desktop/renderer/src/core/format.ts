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
 * Human-readable size and date formatters for the whole renderer.
 *
 * Each function owns one display convention (for example `5 B` vs `5.0 B`),
 * so callers select the formatter matching their surface. First-party views
 * and the plugin SDK share this module.
 */

import { getIntlLocale, getLocale, t } from "../features/i18n.js";

/** Timeline tool-result size. Empty for missing/invalid values. */
export function fmtSize(bytes: number): string {
  if (!bytes || bytes < 0) return "";
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
}

/** Data-centre sizes, e.g. `1.2 GB` / `0 B`. Shared shape with the tray. */
export function formatBytes(n: number): string {
  if (!n) return "0 B";
  const units = ["B", "KB", "MB", "GB", "TB"];
  let i = 0;
  let v = n;
  while (v >= 1024 && i < units.length - 1) {
    v /= 1024;
    i++;
  }
  return `${v >= 100 ? Math.round(v) : v.toFixed(1)} ${units[i]}`;
}

/** Tab tooltip file size, base 1024. */
export function formatFileSize(bytes: number): string {
  if (!Number.isFinite(bytes) || bytes < 0) return "";
  if (bytes < 1024) return `${bytes} B`;
  const units = ["KB", "MB", "GB", "TB"];
  let value = bytes / 1024;
  let unit = 0;
  while (value >= 1024 && unit < units.length - 1) {
    value /= 1024;
    unit++;
  }
  return `${value < 10 ? value.toFixed(1) : Math.round(value)} ${units[unit]}`;
}

/** Localised date + time, or "" when the timestamp is unusable. */
export function formatTimestamp(ms: number, locale?: string): string {
  if (!Number.isFinite(ms) || ms <= 0) return "";
  try {
    return new Date(ms).toLocaleString(locale, {
      year: "numeric",
      month: "2-digit",
      day: "2-digit",
      hour: "2-digit",
      minute: "2-digit",
    });
  } catch {
    return new Date(ms).toLocaleString();
  }
}

/** Locale-aware short date + time; ISO when the environment has no locale. */
export function formatDateMs(ms: number): string {
  try {
    return new Intl.DateTimeFormat(getIntlLocale(), { dateStyle: "short", timeStyle: "short" }).format(new Date(ms));
  } catch {
    return new Date(ms).toISOString();
  }
}

/** Short month/day label used by the automation history view. */
export function formatDateShort(unixTs: number): string {
  const d = new Date(unixTs * 1000);
  const l = getLocale();
  const mm = String(d.getMonth() + 1).padStart(2, "0");
  const dd = String(d.getDate()).padStart(2, "0");
  if (l === "en") return `${mm}/${dd}`;
  if (l === "zh") return `${Number(mm)}月${Number(dd)}日`;
  if (l === "zh-Hant") return `${Number(mm)}月${Number(dd)}日`;
  return d.toLocaleDateString(getIntlLocale(), { month: "2-digit", day: "2-digit" });
}

/** Localized relative time for the notification centre. */
export function relativeTime(ts: number): string {
  const diff = Date.now() - ts;
  const secs = Math.floor(diff / 1000);
  if (secs < 60) return t("notifications.justNow");
  const mins = Math.floor(secs / 60);
  if (mins < 60) return t("notifications.minutesAgo", { n: mins });
  const hours = Math.floor(mins / 60);
  if (hours < 24) return t("notifications.hoursAgo", { n: hours });
  const days = Math.floor(hours / 24);
  return t("notifications.daysAgo", { n: days });
}

/** Intl.DateTimeFormat is expensive to construct; cache per (locale, options). */
const dateFormatters = new Map<string, Intl.DateTimeFormat>();

/**
 * Cached short date/time formatter. Drop-in for call sites that would
 * otherwise build `new Intl.DateTimeFormat(...)` on every row of a large list.
 */
export function formatLocaleDateTime(ms: number): string {
  const locale = getIntlLocale();
  let formatter = dateFormatters.get(locale);
  if (!formatter) {
    formatter = new Intl.DateTimeFormat(locale, { dateStyle: "short", timeStyle: "short" });
    dateFormatters.set(locale, formatter);
  }
  try {
    return formatter.format(new Date(ms));
  } catch {
    return new Date(ms).toISOString();
  }
}
