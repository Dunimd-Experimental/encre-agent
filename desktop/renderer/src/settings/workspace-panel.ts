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
 * Settings · Workspaces panel.
 *
 * `WorkspaceManager` supports inline mounting via `openInto`, so this panel
 * hosts the exact same component the chat view uses — identical list /
 * settings / archive views with no duplicate implementation and no popup. A
 * dedicated instance is created here because a single manager owns exactly
 * one mount point; the chat-view modal keeps its own separate instance.
 */

import { WorkspaceManager } from "../session/workspace.js";

/** `window` property key under which the settings-panel `WorkspaceManager`
 * instance is cached across renders. */
const PANEL_INSTANCE_KEY = "__workspaceMgrPanel";

/**
 * Render the Workspaces settings panel.
 *
 * Mounts a `WorkspaceManager` (reusing the cached settings-panel instance if
 * present) into the `workspace` panel element and opens it with the settings
 * view as its parent context.
 *
 * @this Settings panel instance supplying `panels.workspace`.
 * @returns Nothing; returns early when the panel element or the chat-view
 *          manager is unavailable.
 */
export function renderWorkspacePanelImpl(this: any): void {
  const panel = this.panels.workspace as HTMLElement | undefined;
  if (!panel) return;
  // The chat-view manager is created alongside the `Workspace` view, and the
  // settings view can only be opened while the app is running, so the
  // instance is expected to exist. Bail out quietly otherwise.
  const chat = (window as unknown as { __workspaceMgr?: WorkspaceManager }).__workspaceMgr;
  if (!chat) return;
  const win = window as unknown as Record<string, WorkspaceManager | undefined>;
  if (!win[PANEL_INSTANCE_KEY]) {
    win[PANEL_INSTANCE_KEY] = new WorkspaceManager(chat.innerWorkspace);
  }
  // The settings view is passed through so that drilling into a workspace
  // opens the same large editor dialog used by the provider / model editors.
  win[PANEL_INSTANCE_KEY]!.openInto(panel, this);
}
