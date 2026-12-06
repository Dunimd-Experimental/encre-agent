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
 * Platform brand icon helper.
 *
 * Every platform icon lives as a static, official brand-colored SVG file
 * under `assets/platforms/<adapter-id>.svg`. Icons are matched by filename
 * only — no SVG markup is hardcoded here. This helper simply renders an
 * `<img>` element pointing at the corresponding folder file.
 */

export const PLATFORM_ICON_BASE = "assets/platforms";

export const SEARCH_ENGINE_ICON_BASE = "assets/search-engines";

/** Absolute URL of the icon file for the given adapter id. */
export function platformIconSrc(id: string): string {
  return `${PLATFORM_ICON_BASE}/${id}.svg`;
}

/** Absolute URL of the icon file for the given search-engine id (e.g. "bing"). */
export function searchEngineIconSrc(id: string): string {
  return `${SEARCH_ENGINE_ICON_BASE}/${id}.svg`;
}

/**
 * Build an `<img>` tag pointing at an arbitrary static icon file.
 *
 * @param src        icon file URL (folder-based, matched by filename)
 * @param size       rendered width/height in px
 * @param extraClass extra CSS class(es) appended to the element
 * @param extraStyle extra inline CSS appended to the style attribute
 */
export function assetIconHtml(src: string, size = 22, extraClass = "", extraStyle = ""): string {
  const cls = extraClass ? ` class="adapter-platform-icon ${extraClass}"` : ` class="adapter-platform-icon"`;
  const style = `flex-shrink:0;object-fit:contain;user-select:none;-webkit-user-drag:none${extraStyle ? ";" + extraStyle : ""}`;
  return `<img src="${src}" alt="" width="${size}" height="${size}" draggable="false"${cls} style="${style}" />`;
}

/**
 * Build an `<img>` tag pointing at the platform icon file for an adapter id
 * (e.g. "telegram" → assets/platforms/telegram.svg).
 *
 * @param id         adapter id (must match the icon filename, e.g. `qqbot`)
 * @param size       rendered width/height in px
 * @param extraClass extra CSS class(es) appended to the element
 * @param extraStyle extra inline CSS appended to the style attribute
 */
export function platformIconHtml(id: string, size = 22, extraClass = "", extraStyle = ""): string {
  return assetIconHtml(platformIconSrc(id), size, extraClass, extraStyle);
}

/**
 * Official Model Context Protocol (MCP) logo as a single-color inline `<svg>`.
 *
 * The mark is the official favicon geometry (`https://modelcontextprotocol.io/favicon.svg`)
 * with the black rounded-square backdrop removed: three stroked segments in
 * `currentColor` so it inherits the surrounding text color and adapts to the
 * active theme — the same way lucide icons do.  Stroke width stays at the
 * official proportion (11.0667/180) because a presentation attribute beats the
 * `.lucide { stroke-width: 1.8 }` inherited value.
 *
 * @param cls optional CSS class(es), e.g. `"lucide lucide-sm"` to reuse the
 *            project's icon size/color utilities.
 */
export function mcpMarkHtml(cls = ""): string {
  const clsAttr = cls ? ` class="${cls}"` : "";
  return `<svg${clsAttr} viewBox="0 0 180 180" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true"><path d="M23.5996 85.2532L86.2021 22.6507C94.8457 14.0071 108.86 14.0071 117.503 22.6507C126.147 31.2942 126.147 45.3083 117.503 53.9519L70.2254 101.23" stroke="currentColor" stroke-width="11.0667" stroke-linecap="round"/><path d="M70.8789 100.578L117.504 53.952C126.148 45.3083 140.163 45.3083 148.806 53.952L149.132 54.278C157.776 62.9216 157.776 76.9357 149.132 85.5792L92.5139 142.198C89.6327 145.079 89.6327 149.75 92.5139 152.631L104.14 164.257" stroke="currentColor" stroke-width="11.0667" stroke-linecap="round"/><path d="M101.853 38.3013L55.553 84.6011C46.9094 93.2447 46.9094 107.258 55.553 115.902C64.1966 124.546 78.2106 124.546 86.8543 115.902L133.154 69.6025" stroke="currentColor" stroke-width="11.0667" stroke-linecap="round"/></svg>`;
}

/**
 * Full-bleed overlay status glyphs (white check / white refresh) rendered on
 * top of QR scans and connector auth surfaces.  These are deliberately static
 * inline SVG — the overlays appear before lucide hydration runs on their
 * container, so they must never depend on `createIcons()` having visited the
 * node.  White color comes from the surrounding `.connector-*-overlay-icon`
 * CSS (currentColor fill).
 *
 * @param kind "check" (scan succeeded) or "refresh" (scan expired, rescan)
 * @param size rendered width/height in px
 */
export function overlayGlyphSvg(kind: "check" | "refresh", size = 32): string {
  const body = kind === "check"
    ? `<path fill="currentColor" d="M9 16.17L4.83 12l-1.42 1.41L9 19 21 7l-1.41-1.41z"/>`
    : `<path fill="currentColor" d="M17.65 6.35A7.96 7.96 0 0012 4c-4.42 0-7.99 3.58-7.99 8s3.57 8 7.99 8c3.73 0 6.84-2.55 7.73-6h-2.08A5.99 5.99 0 0112 18c-3.31 0-6-2.69-6-6s2.69-6 6-6c1.66 0 3.14.69 4.22 1.78L13 11h7V4l-2.35 2.35z"/>`;
  return `<svg viewBox="0 0 24 24" width="${size}" height="${size}" style="color:#fff;display:block">${body}</svg>`;
}

/**
 * File-type glyph + colour class for download rows.  Chrome/Edge show an icon
 * tied to the FILE TYPE (not a generic sheet), so the tile renders an inline
 * SVG — it never depends on lucide being loaded, and the glyph is
 * deterministic (no favicon service that may be unreachable).
 *
 * Returns the complete `<svg>` markup plus the semantic colour class
 * (`img` / `zip` / `audio` / `video` / `pdf` / `doc` / `sheet` / `slide` /
 * `code`, or "" for the generic file glyph).
 */
export function fileTypeGlyph(filename: string): { svg: string; cls: string } {
  const ext = (filename.split(".").pop() || "").toLowerCase();
  const FILE = '<path d="M15 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7Z"/><path d="M14 2v4a2 2 0 0 0 2 2h4"/>';
  const wrap = (paths: string): string =>
    `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">${paths}</svg>`;
  if (["png", "jpg", "jpeg", "gif", "webp", "svg", "ico", "bmp", "avif", "tiff"].includes(ext))
    return { svg: wrap('<rect x="3" y="3" width="18" height="18" rx="2"/><circle cx="9" cy="9" r="2"/><path d="m21 15-3.086-3.086a2 2 0 0 0-2.828 0L6 21"/>'), cls: "img" };
  if (["zip", "rar", "7z", "tar", "gz", "bz2", "xz", "iso"].includes(ext))
    return { svg: wrap('<path d="M21 8v13H3V8"/><path d="M1 3h22v5H1z"/><path d="M10 12h4"/>'), cls: "zip" };
  if (["mp3", "wav", "ogg", "flac", "aac", "m4a", "opus", "mid"].includes(ext))
    return { svg: wrap('<path d="M9 18V5l12-2v13"/><circle cx="6" cy="18" r="3"/><circle cx="18" cy="16" r="3"/>'), cls: "audio" };
  if (["mp4", "mkv", "webm", "avi", "mov", "flv", "m4v"].includes(ext))
    return { svg: wrap('<path d="m22 8-6 4 6 4V8Z"/><rect x="2" y="6" width="14" height="12" rx="2"/>'), cls: "video" };
  if (ext === "pdf")
    return { svg: wrap(`${FILE}<path d="M8 18h8M8 14h8M8 10h3"/>`), cls: "pdf" };
  if (["doc", "docx", "odt", "rtf"].includes(ext))
    return { svg: wrap(`${FILE}<path d="M8 12h8M8 16h5"/>`), cls: "doc" };
  if (["xls", "xlsx", "csv", "ods"].includes(ext))
    return { svg: wrap(`${FILE}<path d="M8 12h8M8 16h8"/>`), cls: "sheet" };
  if (["ppt", "pptx", "odp"].includes(ext))
    return { svg: wrap(`${FILE}<path d="M8 12h8M8 16h8"/>`), cls: "slide" };
  if (["txt", "md", "log", "json", "xml", "html", "css", "js", "ts", "py", "sh", "yaml", "yml", "toml", "ini"].includes(ext))
    return { svg: wrap(`${FILE}<path d="M8 12h8M8 16h5"/>`), cls: "code" };
  return { svg: wrap(FILE), cls: "" };
}

/**
 * Canonical terminal icon SVG data URI used for every terminal chip / tab
 * across the app: the unframed lucide `terminal` glyph — a chevron plus an
 * underscore, no surrounding box.
 */
export function terminalIconDataUri(): string {
  const svg =
    `<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24"` +
    ` fill="none" stroke="#71717a" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">` +
    `<polyline points="4 17 10 11 4 5"/><line x1="12" x2="20" y1="19" y2="19"/></svg>`;
  return `data:image/svg+xml,${encodeURIComponent(svg)}`;
}