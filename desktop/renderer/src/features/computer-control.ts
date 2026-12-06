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
 * computer-control.ts — window-wide "Agent is driving your computer" overlay.
 *
 * The browser feature mounts an overlay inside each embedded webview (see
 * `browser.ts`, hosted in `.browser-webview-wrap`). That host is invisible when
 * the Agent drives the native desktop through the `computer` tool, because no
 * webview exists to cover.
 *
 * This module is the desktop counterpart: it listens to the same global
 * `agent-control-state` broadcast and, when the active target has no webview
 * owner (`webContentsId == null`), mounts the shared overlay over the whole
 * Encre window. It delegates to `createAgentControlOverlay` with
 * `variant: "desktop"` instead of reimplementing the pill and phase machine.
 *
 * Scope note: the overlay covers the Encre window only, not the operating
 * system. Covering every display would require a transparent always-on-top
 * window created by the main process.
 */
import {
  AgentControlOverlayHandle,
  createAgentControlOverlay,
} from "./agent-control.js";

/**
 * Payload the main process broadcasts on `agent-control-state`.
 */
interface AgentControlState {
  /** Whether the Agent is currently controlling anything. */
  active: boolean;
  /**
   * WebContents id of the webview being driven, or `null` when the Agent
   * operates the native desktop instead.
   */
  webContentsId: number | null;
  /** Whether the user grabbed manual control, as reported by main. */
  takenOver?: boolean;
  /** Free-text request string attached to the current control prompt. */
  request?: string | null;
}

let handle: AgentControlOverlayHandle | null = null;
let bound = false;
let takenOver = false;

/** Read the preload bridge exposed as `window.electronAPI`, if any. */
function api(): any {
  return (window as any).electronAPI;
}

/** Destroy the mounted overlay and forget the handle. */
function hide(): void {
  handle?.destroy();
  handle = null;
}

/**
 * Create (or reuse) the desktop overlay and push the current phase plus
 * request state into it.
 */
function show(state: AgentControlState): void {
  if (!handle) {
    handle = createAgentControlOverlay({
      variant: "desktop",
      onTakeover: () => {
        takenOver = true;
        // Tell main about the takeover so its broadcast matches what the pill
        // shows. The computer tool keeps running while the user has control
        // (unlike the browser relay, which main gates), so this is
        // presentation plus intent rather than a hard pause.
        api()?.setAgentTakeover?.(true);
        handle?.setPhase("taken-over");
      },
      onRelease: () => {
        takenOver = false;
        api()?.setAgentTakeover?.(false);
        handle?.setPhase("operating");
      },
    });
    document.body.appendChild(handle.el);
  }
  handle.setPhase(takenOver ? "taken-over" : "operating");
  handle.showRequest(state.request ?? null, (granted: boolean) => {
    api()?.respondAgentControlRequest?.(granted);
  });
}

/**
 * Attach the desktop overlay to the global agent-control broadcast.
 *
 * Idempotent: repeated calls from app bootstrap register only one listener.
 * Only states with no webview owner activate this overlay, so the browser
 * host retains exclusive ownership of its own views.
 *
 * @returns void
 */
export function ensureComputerControlOverlay(): void {
  if (bound) return;
  const bridge = api();
  if (!bridge?.onAgentControl) return;
  bound = true;

  bridge.onAgentControl((state: AgentControlState) => {
    const desktopActive = !!state.active && state.webContentsId == null;
    if (!desktopActive) {
      takenOver = false;
      hide();
      return;
    }
    if (state.takenOver !== undefined) takenOver = !!state.takenOver;
    show(state);
  });
}
