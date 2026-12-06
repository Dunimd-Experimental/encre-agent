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
 * Shared helpers for composer chips (mode / command / attachment / toolbar).
 *
 * Two problems are solved here once for every chip kind:
 *
 * 1. Caret overlap — Chromium paints a collapsed caret flush against an
 *    adjacent non-editable inline element, visually overlapping the chip
 *    border.  Every chip is therefore followed by a separator space text
 *    node and the caret is placed after that space.  getPlainText() trims
 *    the stray space away on send, so serialization is unaffected.
 *
 * 2. Broken close buttons — lucide.createIcons() swaps the inner
 *    <i data-lucide class="chip-icon"> for an <svg>, which destroys any
 *    listener bound to the icon element.  Close handlers are therefore
 *    delegated onto the chip element itself (never replaced) and probe the
 *    event target with closest(".chip-icon").
 */

import { lucideIcon } from "./primitives.js";

/** True when the node is the exact single-space separator this module inserts. */
export function isChipSeparator(node: Node | null | undefined): boolean {
  return !!node && node.nodeType === Node.TEXT_NODE && node.textContent === " ";
}

/** Removes a chip and swallows the separator space that follows it
 * (exact single-space match only — typed prompt text is never touched). */
export function removeChipWithSeparator(chip: Element): void {
  const sep = chip.nextSibling;
  if (isChipSeparator(sep)) sep!.remove();
  chip.remove();
}

/** Moves a chip (and its separator space, if present) to the front of the
 * composer so a newly activated chip lands before the existing draft. */
export function moveChipToFront(input: HTMLElement, chip: Element): void {
  if (input.firstChild === chip) return;
  const sep = chip.nextSibling;
  input.insertBefore(chip, input.firstChild);
  if (isChipSeparator(sep) && sep) input.insertBefore(sep, chip.nextSibling);
}

/**
 * Appends a chip to the end of the composer, inserts the separator space,
 * appends optional remaining text and places the caret right after the
 * separator — typing then continues off the chip border.
 */
export function appendChipWithCaret(input: HTMLElement, chip: HTMLElement, restText?: string): void {
  input.appendChild(chip);
  const sep = document.createTextNode(" ");
  input.appendChild(sep);
  if (restText) input.appendChild(document.createTextNode(restText));
  const sel = window.getSelection();
  if (sel) {
    const range = document.createRange();
    range.setStart(sep, 1);
    range.collapse(true);
    sel.removeAllRanges();
    sel.addRange(range);
  }
}

/**
 * Inserts one or more chips at the current caret (or appends them when the
 * composer is not focused), with a separator space after the last chip so
 * the caret never sits flush against a chip border.
 */
export function insertChipsAtCaret(input: HTMLElement, chips: HTMLElement[]): void {
  const sel = window.getSelection();
  const inInput = sel && sel.rangeCount > 0 && input.contains(sel.anchorNode);
  const frag = document.createDocumentFragment();
  for (const chip of chips) frag.appendChild(chip);
  frag.appendChild(document.createTextNode(" "));
  if (inInput) {
    const range = sel!.getRangeAt(0);
    range.deleteContents();
    range.insertNode(frag);
    range.collapse(false);
    sel!.removeAllRanges();
    sel!.addRange(range);
  } else {
    input.appendChild(frag);
    const sel2 = window.getSelection();
    if (sel2) {
      const range = document.createRange();
      range.selectNodeContents(input);
      range.collapse(false);
      sel2.removeAllRanges();
      sel2.addRange(range);
    }
  }
}

/**
 * Wires the chip's close affordance (× on hover) via event delegation on the
 * chip element itself — see the module doc for why the icon element cannot
 * carry the listener.  Also covers the <img class="chip-icon"> variant.
 */
export function wireChipClose(chip: HTMLElement, onClose: () => void): void {
  chip.addEventListener("click", (e) => {
    if ((e.target as Element)?.closest?.(".chip-icon")) {
      e.stopPropagation();
      onClose();
    }
  });
}

/* ── Chip builders ──────────────────────────────────────────────────────
 * One source for the inner markup and the element construction shared by
 * every chip kind (mode / command / attachment / restored chips and the
 * display-only badges in the chat transcript).  Callers keep ownership of
 * class names, data attributes and escaping; the icon/label skeleton and
 * the 12px chip-icon sizing live here and only here. */

/** Leading icon of a chip: a lucide glyph by name, or an `<img>` when the
 * icon is a data URI (attachment folder/terminal/file icons).  Empty string
 * when neither is given — a chip with no resolvable glyph renders label
 * only.  Label callers pre-escape their text. */
export function chipIconHtml(icon?: string, iconSrc?: string): string {
  if (iconSrc) return `<img src="${iconSrc}" class="chip-icon" style="width:12px;height:12px;margin:0 2px 0 0">`;
  if (!icon) return "";
  return lucideIcon(icon, "chip-icon", "width:12px;height:12px;");
}

/** Inner body shared by every chip: optional icon followed by the label
 * span.  `label` is interpolated verbatim — escape at the call site. */
export function chipBodyHtml(icon?: string, label = "", iconSrc?: string): string {
  return `${chipIconHtml(icon, iconSrc)}<span>${label}</span>`;
}

export interface ChipSpec {
  /** Chip class, e.g. "mode-chip" / "command-chip". */
  className: string;
  /** Optional icon (lucide name) and/or icon data-URI source. */
  icon?: string;
  iconSrc?: string;
  /** Label text interpolated verbatim — pre-escaped by the caller. */
  label: string;
  /** Extra attributes: `data-mode`, `data-command`, `data-path`, … */
  attrs?: Record<string, string>;
}

/** Builds one non-editable chip element (span, contentEditable=false) from
 * a spec.  The caller wires the close affordance (wireChipClose) and
 * manages insertion + the separator space (appendChipWithCaret /
 * ensureChipSeparator) so each insertion path keeps its own semantics. */
export function buildChip(spec: ChipSpec): HTMLElement {
  const chip = document.createElement("span");
  chip.contentEditable = "false";
  chip.className = spec.className;
  if (spec.attrs) {
    for (const [k, v] of Object.entries(spec.attrs)) chip.setAttribute(k, v);
  }
  chip.innerHTML = chipBodyHtml(spec.icon, spec.label, spec.iconSrc);
  return chip;
}

/** Returns the zero-width sentinel text node immediately before `chip`,
 * creating it (and the trailing one) if missing.  Its offset 0 is the
 * canonical "cell in front of the chip" caret position. */
export function chipLeadingSentinel(chip: Element): Text {
  ensureChipSentinels(chip);
  return chip.previousSibling as Text;
}

/** Guarantees the single-space separator after `chip` (inserts one only
 * when the next sibling is not already a separator) so the caret never
 * sits flush against the chip border. */
export function ensureChipSeparator(chip: Element): void {
  if (!isChipSeparator(chip.nextSibling)) chip.after(document.createTextNode(" "));
}

/** Zero-width space used as an atomic-node caret sentinel — the same
 *  technique Lexical/ProseMirror apply around non-editable inline nodes. */
export const CHIP_ZWSP = "\u200B";

function isZwsp(n: Node | null): boolean {
  return !!n && n.nodeType === Node.TEXT_NODE && n.textContent === CHIP_ZWSP;
}

/** Brackets `chip` with zero-width text sentinels on both sides.  Every
 * caret position adjacent to the chip then lives inside a real text node,
 * so Chromium never has to paint the degenerate element-boundary caret
 * flush on the chip border, and arrow navigation steps through natural
 * text cells instead of hopping over the chip.  Cheap to call repeatedly;
 * sentinels are stripped from serialization by getPlainText.  Never insert
 * a real space in front of a chip for caret placement — the sentinel cell
 * is the only "cell before the chip"; visible leading spaces would otherwise
 * be re-added by the caret guard after deletion, producing an undeletable
 * phantom cell at the composer's start. */
export function ensureChipSentinels(chip: Element): void {
  if (!isZwsp(chip.previousSibling)) {
    chip.before(document.createTextNode(CHIP_ZWSP));
  }
  if (!isZwsp(chip.nextSibling)) {
    chip.after(document.createTextNode(CHIP_ZWSP));
  }
}
