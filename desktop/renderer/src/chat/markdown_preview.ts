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

import { renderMarkdown, handleMarkdownContentClick, normalizeMarkdownWinPaths } from "./chat_markdown.js";
import { createLucideIcons } from "./chat_tool_display.js";

/** Options accepted by {@link MarkdownPreviewView}. */
export interface MarkdownPreviewOptions {
  /** Called when the user activates a relative link inside the preview. */
  onOpenLink?: (url: string) => void;
}

/**
 * Read-only Markdown viewer rendered into a caller-supplied container.
 *
 * The view renders sanitized HTML via {@link renderMarkdown}, rewrites relative
 * image sources so they resolve through the local protocol handler, and routes
 * all click interactions (copy buttons, anchors, links) through the shared
 * markdown click delegate.
 */
export class MarkdownPreviewView {
  /** Root element the view owns and renders into. */
  readonly container: HTMLElement;
  private _body: HTMLElement;
  private _raw = "";
  private _basePath = "";
  private _destroyed = false;
  private _onOpenLink?: (url: string) => void;

  /**
   * Builds the preview skeleton inside `container` and wires up click handling.
   *
   * @param container Element the preview renders into; styled as a flex column.
   * @param _title Unused; the title is drawn by the hosting tab bar.
   * @param opts Optional behaviour, such as the relative-link callback.
   */
  constructor(container: HTMLElement, _title?: string, opts?: MarkdownPreviewOptions) {
    this.container = container;
    this._onOpenLink = opts?.onOpenLink;
    container.style.cssText = "display:flex;flex-direction:column;flex:1;min-height:0;height:100%;";
    container.innerHTML = `<div class="markdown-preview-body"></div>`;
    this._body = container.querySelector(".markdown-preview-body")!;
    this._body.addEventListener("click", (e) => this._onClick(e));
  }

  /**
   * Replaces the preview content and re-renders it.
   *
   * @param markdown Raw Markdown source to render.
   * @param basePath Optional document base directory used to resolve relative
   *                 image paths; once set it persists across calls.
   */
  setContent(markdown: string, basePath?: string): void {
    this._raw = markdown;
    if (basePath !== undefined) this._basePath = basePath;
    this._render();
  }

  /**
   * No-op: the document title is displayed by the hosting tab bar, not here.
   *
   * @param _title Ignored.
   */
  setTitle(_title: string): void {
    // title is shown in the tab bar
  }

  /**
   * Rewrites `<img src>` attributes so images resolve through the local
   * protocol handler.
   *
   * Absolute URLs, data URIs, protocol URLs and fragment links are left
   * untouched. Relative sources are decoded (markdown-it percent-encodes
   * non-ASCII names), then joined onto the document's base directory, while
   * absolute Windows paths are used verbatim.
   *
   * @param html Rendered HTML whose image sources are rewritten in place.
   * @returns HTML with local image sources pointed at `local:///...`.
   */
  private _resolveImages(html: string): string {
    if (!this._basePath) return html;
    const dir = this._basePath.replace(/\\/g, "/").replace(/\/?$/, "/");
    return html.replace(/<img\s+[^>]*src="([^"]+)"[^>]*>/gi, (match, src: string) => {
      if (/^(https?:|data:|local:\/\/\/|file:\/\/|\/|#)/i.test(src)) return match;
      // markdown-it percent-encodes non-ASCII srcs (CJK file names) -- decode
      // before resolving, Chromium re-encodes on the wire and the local
      // protocol handler decodes again.
      let rel = src.replace(/\\/g, "/");
      try { rel = decodeURIComponent(rel); } catch { /* keep encoded */ }
      // Absolute Windows path (D:/...) -- a full filesystem location, never
      // join it onto the document's base directory.
      if (/^[a-zA-Z]:\//.test(rel)) {
        return match.replace(`src="${src}"`, `src="local:///${rel}"`);
      }
      const parts = dir.split("/").filter(Boolean);
      for (const seg of rel.split("/")) {
        if (seg === "..") { if (parts.length > 1) parts.pop(); }
        else if (seg !== "." && seg) parts.push(seg);
      }
      return match.replace(`src="${src}"`, `src="local:///${parts.join("/")}"`);
    });
  }

  /**
   * Delegates every click inside the preview body to the shared markdown
   * interaction handler.
   *
   * The delegate owns code-block copy (clipboard write plus the copy-flash
   * checkmark) and all link handling: `#section` anchors scroll in place,
   * external URLs go through the app-wide link funnel
   * (`default_link_behavior`), and relative file paths are forwarded to the
   * owner through {@link MarkdownPreviewOptions.onOpenLink}.
   *
   * @param e Click event originating inside the preview body.
   */
  private _onClick(e: MouseEvent): void {
    handleMarkdownContentClick(this._body, e, {
      onOpenFile: (href) => this._onOpenLink?.(href),
    });
  }

  /**
   * Renders the current Markdown source into the body element.
   *
   * Normalizes Windows paths, renders Markdown to HTML, rewrites image
   * sources, then hydrates the Lucide icon placeholders. Does nothing once the
   * view has been destroyed.
   */
  private _render(): void {
    if (this._destroyed) return;
    this._body.innerHTML = renderMarkdown(normalizeMarkdownWinPaths(this._raw));
    this._body.innerHTML = this._resolveImages(this._body.innerHTML);
    // Lucide only swaps `[data-lucide]` placeholders it is pointed at; without
    // this pass the code-block copy buttons stay empty 0x0 shells.
    createLucideIcons(this._body);
  }

  /**
   * Tears down the view: clears the container contents and blocks further
   * renders. Safe to call once; later {@link _render} calls are ignored.
   */
  destroy(): void {
    this._destroyed = true;
    this.container.innerHTML = "";
  }
}
