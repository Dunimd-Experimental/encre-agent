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
 * Internationalization (i18n) subsystem.
 *
 * Provides the translation core for the renderer: a `t()` string getter with
 * `{placeholder}` interpolation and a two-tier locale fallback (current locale
 * then English), cached lookups, plus DOM binding helpers that refresh text,
 * placeholders and titles on any element carrying `data-i18n*` attributes.
 */

import { getState, subscribe, setSettings } from "../core/state.js";
import { LOCALE_REGISTRY, LAZY_LOCALE_LOADERS } from "../locales/registry.js";

// esbuild --define:BUILD_LOCALES=["zh","en",...] — set at build time.
// Falls back to ALL registry locales when undefined (local dev / no flag).
const BUILD_LOCALES: readonly string[] = ["ar", "de", "en", "es", "he", "ja", "ko", "pt", "tr", "zh", "zh-Hant"] as const;

/** All UI locales supported by the renderer. */
export type Locale = "zh" | "en" | "zh-Hant" | "ja" | "ko" | "de" | "es" | "pt" | "tr" | "ar" | "he";

/** Stable list of supported locales (display order in the language picker).
 *  Sorted alphabetically by locale code (A→Z); display labels stay native. */
export const LOCALES = BUILD_LOCALES as readonly Locale[];

export interface LocaleMessages {
  [key: string]: string | LocaleMessages;
}

/** Maps a UI locale to its BCP-47 tag for Intl APIs and the `<html lang>` attribute. */
export function intlTagOf(locale: Locale): string {
  switch (locale) {
    case "zh": return "zh-CN";
    case "zh-Hant": return "zh-TW";
    case "en": return "en-US";
    default: return locale;
  }
}

/** BCP-47 tag of the currently active locale (for toLocaleString / toLocaleDateString). */
export function getIntlLocale(): string {
  return intlTagOf(getLocale());
}

// Only the eagerly bundled tables (zh + en) start out populated.  Every other
// locale is installed by ensureLocale() when it is selected — see
// LAZY_LOCALE_LOADERS for why the rest are not in the entry chunk.
// `var`, not `const`: a circular module-init window can call t() before this
// module body runs.  `var` bindings exist as undefined there, so t() can
// detect the not-ready state instead of tripping a TDZ ReferenceError.
var translations: Partial<Record<Locale, LocaleMessages>> = { ...LOCALE_REGISTRY };

var currentLocale: Locale = "en";

type LocaleChangeCallback = (locale: Locale) => void;
const localeChangeCallbacks: Set<LocaleChangeCallback> = new Set();

const _localeLoads = new Map<Locale, Promise<void>>();

/**
 * Ensures the translation table for `locale` is loaded.
 *
 * zh/en are always present; every other locale is fetched from its own chunk on
 * first use.  Resolves immediately when the table is already installed, and
 * never rejects — a failed load leaves the English fallback in place so the UI
 * stays readable instead of rendering raw keys.
 */
export async function ensureLocale(locale: Locale): Promise<void> {
  if (Object.keys(translations[locale] ?? {}).length > 0) return;
  const loader = (LAZY_LOCALE_LOADERS as Record<string, (() => Promise<LocaleMessages>) | undefined>)[locale];
  if (!loader) return;
  let pending = _localeLoads.get(locale);
  if (!pending) {
    pending = loader()
      .then((messages) => {
        translations[locale] = messages;
        clearLocaleCache();
      })
      .catch(() => { /* keep the en fallback */ })
      .finally(() => { _localeLoads.delete(locale); });
    _localeLoads.set(locale, pending);
  }
  await pending;
}

/** Sets the active locale, persists it and notifies subscribers. */
export function setLocale(locale: Locale): void {
  applyLocale(locale);
  _localeSource = "explicit";
  try {
    localStorage.setItem("encre-locale", locale);
    // A persisted, explicitly-chosen locale.  Later backend `config_data`
    // frames must NOT override this (see adoptBackendLocale).
    localStorage.setItem("encre-locale-explicit", "1");
  } catch {}
}

/** Applies a locale to the DOM and notifies listeners WITHOUT persisting.
 *  Boot-time resolution uses this so a fallback guess (OS language, or the
 *  English default) never overwrites a real user choice. */
export function applyLocale(locale: Locale): void {
  currentLocale = locale;
  document.documentElement.setAttribute("data-locale", locale);
  document.documentElement.lang = intlTagOf(locale);
  // RTL: ar/he get a full mirrored layout. The UI now uses logical CSS
  // properties (inset-inline-*, margin-inline-*, …), so dir="rtl" mirrors
  // the shell and panels correctly while LTR locales are unaffected.
  document.documentElement.dir = locale === "ar" || locale === "he" ? "rtl" : "ltr";
  clearLocaleCache();
  localeChangeCallbacks.forEach((cb) => cb(locale));
  // Lazy tables: a locale outside zh/en resolves a moment later.  Re-run the
  // change callbacks once it lands so the UI switches to the selected language
  // instead of staying on the English fallback of that first pass.
  if (Object.keys(translations[locale] ?? {}).length === 0) {
    void ensureLocale(locale).then(() => {
      if (currentLocale !== locale) return;
      clearLocaleCache();
      localeChangeCallbacks.forEach((cb) => cb(locale));
    });
  }
}

/** Registers a callback fired whenever the locale changes; returns an unsubscribe fn. */
export function onLocaleChange(cb: LocaleChangeCallback): () => void {
  localeChangeCallbacks.add(cb);
  return () => localeChangeCallbacks.delete(cb);
}

/** Returns the currently active locale. */
export function getLocale(): Locale {
  return currentLocale;
}

/** Where the active locale came from. Only an "explicit" source (localStorage
 *  pick or the backend's persisted setting) may never be overridden by the
 *  async backend push; "cache" (main-process boot cache) and "guess" (OS
 *  language) are repairable once `config_data` lands. */
let _localeSource: "explicit" | "cache" | "guess" = "guess";

/** Initializes the locale from storage/settings, falling back to the English product default. */
export function initLocale(): void {
  const stored = localStorage.getItem("encre-locale") as Locale | null;
  if (stored && (LOCALES as readonly string[]).includes(stored)) {
    applyLocale(stored);
    _localeSource = "explicit";
    try {
      setSettings({ ...getState().settings, language: stored });
    } catch {}
    return;
  }
  try {
    const st = getState();
    const settingsLang = st.settings.language as Locale | undefined;
    if (settingsLang && (LOCALES as readonly string[]).includes(settingsLang)) {
      applyLocale(settingsLang);
      _localeSource = "explicit";
      return;
    }
  } catch {}
  // Main-process cache injected by preload (last locale from the previous
  // session). Real user data, not a guess — it survives a renderer profile
  // losing its localStorage writes, so the first frame is already in the
  // user's language and no backend round-trip is needed to fix it. Only
  // trusted when the main process actually holds a previous session's value
  // (localeKnown); a bare default like "en" must stay a guess so the
  // backend's persisted `language` can repair it. "cache" still ranks BELOW
  // the backend's own persisted setting, which adoptBackendLocale enforces.
  const injectedAppearance = window.encreInitialAppearance;
  if (
    injectedAppearance?.localeKnown &&
    injectedAppearance.locale &&
    (LOCALES as readonly string[]).includes(injectedAppearance.locale)
  ) {
    applyLocale(injectedAppearance.locale as Locale);
    _localeSource = "cache";
    return;
  }
  // No stored value, no settings, no boot cache. Product default: English.
  // This is also the normal state of a SECOND window (the ESD) at boot: it
  // runs initLocale() before the backend has pushed `config_data`, so
  // `settings.language` is still empty. Both windows therefore start English
  // and stay consistent; NOT persisted here — this is a guess, and
  // adoptBackendLocale() applies the real setting the moment it arrives.
  applyLocale("en");
  _localeSource = "guess";
}

/**
 * Adopts the backend's `language` setting when the current locale did not
 * come from an explicit, authoritative choice.
 *
 * Source ranking (highest wins, each guard required):
 * 1. "explicit" — the localStorage pick or a locale already resolved from
 *    the backend setting. Never overridden by an async push.
 * 2. "cache" — the main-process boot cache from the previous session. It is
 *    a shadow of the real choice and can go stale (e.g. a hard kill inside
 *    demo mode's transient English); the backend's persisted `language`
 *    repairs it as soon as `config_data` lands.
 * 3. "guess" — the English product default, always repairable.
 *
 * The localStorage explicit flag adds a cross-window guard: the ESD and the
 * main window share it, so neither adopts a backend value over a real pick.
 * Demo mode is skipped entirely — its transient English appearance must not
 * fight the backend push.
 */
export function adoptBackendLocale(language: unknown): void {
  if (_localeSource === "explicit") return;
  try {
    const dm = getState().settings.demo_mode;
    if (dm === true || dm === "true") return;
    if (localStorage.getItem("encre-locale-explicit") === "1") return;
  } catch {
    return;
  }
  if (typeof language !== "string") return;
  if (!(LOCALES as readonly string[]).includes(language)) return;
  if (currentLocale === language) return;
  applyLocale(language as Locale);
  _localeSource = "explicit";
}

type StringGetter = () => string;

const pendingSubscribers: Set<StringGetter> = new Set();
var stringCache: Map<string, string> = new Map();

/**
 * Translates a dotted key (e.g. `chat.send`) with optional `{param}` interpolation.
 *
 * @param key    - Dotted translation key.
 * @param params - Optional map of placeholder name → value.
 * @returns The translated string, or the key itself when no translation exists.
 */
export function t(key: string, params?: Record<string, string | number>): string {
  // This function is reachable during a circular module-init window (one
  // module calls t() while the i18n body has not executed yet).  In that
  // window the cache/table bindings are not initialized; returning the key is
  // correct and, crucially, cannot throw and abort the importing module.
  const cache = typeof stringCache === "undefined" ? null : stringCache;
  if (!cache) return key;
  const cacheKey = params ? `${currentLocale}:${key}:${JSON.stringify(params)}` : `${currentLocale}:${key}`;
  if (cache.has(cacheKey)) {
    return cache.get(cacheKey)!;
  }

  const keys = key.split(".");
  const lookup = (locale: Locale): unknown => {
    let value: unknown = typeof translations === "undefined" ? undefined : translations[locale];
    for (const k of keys) {
      if (value && typeof value === "object" && k in value) {
        value = (value as LocaleMessages)[k];
      } else {
        return undefined;
      }
    }
    return value;
  };

  let value = lookup(currentLocale);
  if (typeof value !== "string" && currentLocale !== "en") {
    value = lookup("en");
  }

  let result = typeof value === "string" ? value : key;

  if (params) {
    for (const [k, v] of Object.entries(params)) {
      result = result.replace(new RegExp(`\\{${k}\\}`, "g"), String(v));
    }
  }

  cache.set(cacheKey, result);
  return result;
}

/** Registers a getter invoked whenever the locale cache is cleared. */
export function subscribeLocale(fn: StringGetter): () => void {
  pendingSubscribers.add(fn);
  return () => pendingSubscribers.delete(fn);
}

/** Clears the translation cache and re-runs all pending locale subscribers. */
export function clearLocaleCache(): void {
  stringCache.clear();
  pendingSubscribers.forEach((fn) => fn());
}

/** Applies translations to all `data-i18n*` elements in the document. */
export function applyI18n(): void {
  document.querySelectorAll("[data-i18n]").forEach((el) => {
    const key = el.getAttribute("data-i18n");
    if (key) {
      el.textContent = t(key);
    }
  });
  document.querySelectorAll("[data-i18n-placeholder]").forEach((el) => {
    const key = el.getAttribute("data-i18n-placeholder");
    if (key && "placeholder" in (el as HTMLInputElement)) {
      (el as HTMLInputElement).placeholder = t(key);
    }
  });
  document.querySelectorAll("[data-i18n-title]").forEach((el) => {
    const key = el.getAttribute("data-i18n-title");
    if (key) {
      el.setAttribute("data-tooltip", t(key));
    }
  });
}

/** Replaces the translation table for a single locale and clears the cache. */
export function loadTranslations(locale: Locale, messages: LocaleMessages): void {
  translations[locale] = messages;
  clearLocaleCache();
}

/** Installs every provided locale table at once and clears the cache. */
export function loadAllTranslations(messages: Partial<Record<Locale, LocaleMessages>>): void {
  for (const loc of LOCALES) {
    const table = messages[loc];
    // Skip empty/absent tables so they cannot masquerade as "loaded" and stop
    // ensureLocale() from fetching the real chunk later.
    if (table && Object.keys(table).length > 0) {
      translations[loc] = table;
    }
  }
  clearLocaleCache();
}

/** Creates a cached string getter bound to a fixed translation key. */
export function createLocaleGetter(key: string): StringGetter {
  return () => t(key);
}
