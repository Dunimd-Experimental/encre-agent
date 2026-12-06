# Plugin UI SDK — complete reference

Verbatim TypeScript declarations of the frontend SDK a plugin UI uses
(`sdk/dist/contract.d.ts` and `sdk/dist/index.d.ts`). Slots, `ea-ui-*`
class aliases, RPC names, iframe allowlist, contribution kinds and every
SDK function with its signature — this is the whole frontend surface.

## `contract.d.ts`

```ts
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
 * Plugin UI contract — the single source of truth for every surface a
 * plugin may reach.  The renderer registries (`ui/ea_ui.ts`,
 * `ui/components.ts`) and the distributable SDK are generated/validated
 * against this file; do not add a second alias list anywhere else.
 */
export declare const PLUGIN_SDK_VERSION = "0.5.1";
export declare const PLUGIN_UI_CONTRACT_VERSION = 1;
/** External `ea-ui-*` class -> first-party class(es). */
export declare const EA_UI_CLASS_MAP: {
    readonly "ea-ui-card": "settings-card";
    readonly "ea-ui-panel": "settings-panel";
    readonly "ea-ui-row": "settings-item-row";
    readonly "ea-ui-row-info": "settings-item-info";
    readonly "ea-ui-row-title": "settings-item-title";
    readonly "ea-ui-row-desc": "settings-item-desc";
    readonly "ea-ui-row-control": "settings-item-control";
    readonly "ea-ui-section-title": "settings-section-title";
    readonly "ea-ui-nav-item": "settings-nav-item";
    readonly "ea-ui-divider": "settings-item-divider";
    readonly "ea-ui-dropdown": "settings-dropdown-wrap";
    readonly "ea-ui-dropdown-wrap": "settings-dropdown-wrap";
    readonly "ea-ui-dropdown-trigger": "settings-dropdown-trigger";
    readonly "ea-ui-dropdown-menu": "settings-dropdown";
    readonly "ea-ui-dropdown-item": "settings-dropdown-item";
    readonly "ea-ui-dropdown-chevron": "settings-dropdown-chevron";
    readonly "ea-ui-input": "settings-text-input";
    readonly "ea-ui-textarea": "setting-rich-text";
    readonly "ea-ui-color-picker": "settings-color-picker-wrap";
    readonly "ea-ui-color-picker-trigger": "settings-color-picker-trigger";
    readonly "ea-ui-color-picker-dot": "settings-color-picker-dot";
    readonly "ea-ui-color-picker-value": "settings-color-picker-value";
    readonly "ea-ui-color-picker-panel": "settings-color-picker-panel";
    readonly "ea-ui-color-picker-sv": "settings-color-picker-sv";
    readonly "ea-ui-color-picker-cursor": "settings-color-picker-cursor";
    readonly "ea-ui-color-picker-hue": "settings-color-picker-hue";
    readonly "ea-ui-color-picker-hue-thumb": "settings-color-picker-hue-thumb";
    readonly "ea-ui-color-picker-rgb": "settings-color-picker-rgb";
    readonly "ea-ui-color-picker-chan": "settings-color-picker-chan";
    readonly "ea-ui-color-picker-hex": "settings-text-input settings-color-picker-hex";
    readonly "ea-ui-switch": "toggle-switch";
    readonly "ea-ui-switch-slider": "toggle-slider";
    readonly "ea-ui-switch-sm": "toggle-switch toggle-sm";
    readonly "ea-ui-button": "btn";
    readonly "ea-ui-button-sm": "btn btn-sm";
    readonly "ea-ui-icon-button": "btn-icon";
    readonly "ea-ui-button-danger": "btn-icon btn-icon--danger";
};
export type EaUiClassAlias = keyof typeof EA_UI_CLASS_MAP;
/** Module-level controls exposed through `EA_UI_MODULES`. */
export declare const EA_UI_MODULE_NAMES: readonly ["ea-ui-animate", "ea-ui-breadcrumbs", "ea-ui-context-menu", "ea-ui-dialog", "ea-ui-error-card", "ea-ui-icon", "ea-ui-info-widget", "ea-ui-input-expand", "ea-ui-log-view", "ea-ui-permission", "ea-ui-progress", "ea-ui-scrollbar", "ea-ui-select", "ea-ui-shortcut", "ea-ui-slash-commands", "ea-ui-splash", "ea-ui-tab-tooltip", "ea-ui-toast", "ea-ui-tool-body", "ea-ui-tool-meta", "ea-ui-tooltip", "ea-ui-transition", "ea-ui-view"];
export type EaUiModuleName = (typeof EA_UI_MODULE_NAMES)[number];
/** JSON-safe RPC methods a plugin worker may invoke. */
export declare const EA_UI_RPC_NAMES: readonly ["context-menu.show", "context-menu.close", "context-menu.render-items", "context-menu.item-html", "dialog.confirm", "dialog.prompt", "dialog.alert", "dialog.progress.open", "dialog.progress.update", "dialog.progress.set-message", "dialog.progress.set-sub-message", "dialog.progress.succeed", "dialog.progress.fail", "dialog.progress.cancel", "tooltip.set-model", "tooltip.show-at", "tooltip.hide", "tab-tooltip.format-file-size", "tab-tooltip.format-timestamp", "tab-tooltip.build", "tab-tooltip.apply", "toast.show", "permission.show", "icon.platform-html", "icon.platform-src", "icon.search-engine-src", "icon.asset-html", "view.switch-to", "view.current", "transition.step", "transition.default-duration", "splash.hide", "tool-body.diff", "tool-body.terminal", "tool-body.web-results", "tool-body.web-fetched", "tool-body.pre", "tool-meta.for", "tool-meta.label", "tool-meta.icon", "tool-meta.source", "tool-meta.is-plugin", "tool-meta.is-hidden", "tool-meta.count", "shortcut.format", "shortcut.lookup", "shortcut.augment-title", "shortcut.platform-label", "slash-commands.find", "slash-commands.parse", "slash-commands.matching", "error-card.render", "select.render", "select.bind", "progress.bar", "log-view.mount", "log-view.destroy", "crumbs.render", "input-expand.attach", "scrollbar.init", "animate.show", "animate.hide", "animate.remove", "animate.show-view", "animate.hide-view", "info-widget.chip", "info-widget.card", "color-picker.render", "color-picker.bind", "widget.render"];
export type EaUiRpcName = (typeof EA_UI_RPC_NAMES)[number];
/** RPC methods safe to expose to an iframe (no parent-DOM selectors). */
export declare const EA_UI_IFRAME_RPC_ALLOWLIST: readonly ["dialog.confirm", "dialog.prompt", "dialog.alert", "tab-tooltip.format-file-size", "tab-tooltip.format-timestamp", "tab-tooltip.build", "toast.show", "permission.show", "icon.platform-html", "icon.platform-src", "icon.search-engine-src", "icon.asset-html", "view.switch-to", "view.current", "splash.hide", "tool-body.diff", "tool-body.terminal", "tool-body.web-results", "tool-body.web-fetched", "tool-body.pre", "tool-meta.for", "tool-meta.label", "tool-meta.icon", "tool-meta.source", "tool-meta.is-plugin", "tool-meta.is-hidden", "tool-meta.count", "shortcut.format", "shortcut.lookup", "shortcut.augment-title", "shortcut.platform-label", "slash-commands.find", "slash-commands.parse", "slash-commands.matching", "select.render", "progress.bar", "crumbs.render", "info-widget.chip", "info-widget.card", "widget.render"];
/** Stable slot ids a plugin may override declaratively or dynamically. */
export declare const PLUGIN_SLOTS: {
    readonly sessionRow: "session.row";
    readonly modelProviderRow: "model.provider-row";
    readonly assistBoard: "assist.board";
    readonly marketCard: "market.card";
    readonly marketDetail: "market.detail";
    readonly chatToolCard: "chat.tool.card";
};
export type PluginSlotId = (typeof PLUGIN_SLOTS)[keyof typeof PLUGIN_SLOTS];
/** Contribution kinds accepted by the backend and renderer. */
export declare const PLUGIN_CONTRIBUTION_KINDS: readonly ["theme", "settings", "context_menu", "search_mode", "ui_override", "js_module"];
export type PluginContributionKind = (typeof PLUGIN_CONTRIBUTION_KINDS)[number];
/** Kinds of additive UI locations.  Anchors themselves are NOT enumerated:
 *  a plugin declares any anchor id, or a CSS selector, and the renderer
 *  mounts it there — no host-side case is needed for a new position. */
export declare const PLUGIN_LOCATION_KINDS: readonly ["inline", "section", "tab", "menu-item", "panel"];
export type PluginLocationKind = (typeof PLUGIN_LOCATION_KINDS)[number];
/** Where a fragment is inserted relative to its anchor container. */
export declare const PLUGIN_LOCATION_POSITIONS: readonly ["append", "prepend", "before", "after", "replace"];
export type PluginLocationPosition = (typeof PLUGIN_LOCATION_POSITIONS)[number];
/**
 * The single source of truth for EVERY first-party UI control.
 *
 * Each template is the exact fragment the renderer emits; `{token}` slots are
 * filled verbatim (callers escape their own values, exactly like the existing
 * container helpers).  `extraCls` / `attrs` / `extra` / `style` are the
 * supported customisation points: omitting them yields the untouched
 * first-party look, supplying them lets a plugin restyle or extend a control
 * without inventing a parallel component library.
 *
 * `ui/widgets.ts` renders these in the renderer; the distributable SDK
 * mirrors the same table.  `tmp/check_widgets.mjs` compares both outputs
 * byte-for-byte so the two can never drift.
 */
export declare const EA_UI_WIDGETS: Record<string, {
    tpl: string;
    label: string;
}>;
```

## `index.d.ts`

```ts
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
 * Encre Plugin UI SDK — single entry point for every plugin-facing surface.
 *
 * Re-exports the plugin UI contract in one place:
 *   - the `ea-ui-*` control classes (EA_UI_CLASS_MAP),
 *   - module-level components (EA_UI_MODULE_NAMES),
 *   - the JSON-safe RPC methods (EA_UI_RPC_NAMES),
 *   - slots and declarative contributions (PLUGIN_SLOTS and the builders below).
 *
 * The same module runs in both supported plugin frontends:
 *   - worker modules injected with `globalThis.Encre`;
 *   - iframe providers injected with `window.encre`.
 */
import { EA_UI_CLASS_MAP, EA_UI_MODULE_NAMES, EA_UI_RPC_NAMES, EA_UI_IFRAME_RPC_ALLOWLIST, PLUGIN_SLOTS, PLUGIN_CONTRIBUTION_KINDS, PLUGIN_SDK_VERSION, PLUGIN_UI_CONTRACT_VERSION, type EaUiClassAlias, type EaUiModuleName, type EaUiRpcName, type PluginSlotId, type PluginContributionKind, type PluginLocationKind } from "./contract.js";
export { EA_UI_CLASS_MAP, EA_UI_MODULE_NAMES, EA_UI_RPC_NAMES, EA_UI_IFRAME_RPC_ALLOWLIST, PLUGIN_SLOTS, PLUGIN_CONTRIBUTION_KINDS, PLUGIN_SDK_VERSION, PLUGIN_UI_CONTRACT_VERSION, };
export type { EaUiClassAlias, EaUiModuleName, EaUiRpcName, PluginSlotId, PluginContributionKind, PluginLocationKind };
/**
 * Options for an additive {@link setSlot} mount.
 *
 * Without options the call takes the slot over (the original behaviour).
 * With `mode: "append"` the fragment is mounted at `anchor` instead — an
 * element id or any CSS selector — so a plugin can place UI in a position
 * it declares rather than only in a first-party slot.
 */
export interface SlotOptions {
    /** `"append"` mounts additively at `anchor`; omitted replaces the slot. */
    mode?: "append";
    /** Anchor element id or CSS selector (defaults to the slot id). */
    anchor?: string;
    /** Location kind used for layout and styling. */
    kind?: PluginLocationKind;
    /** Sort order among sibling fragments at the same anchor. */
    order?: number;
    /** Optional title shown by section/tab/panel locations. */
    title?: string;
    /** Optional icon (EA-UI icon alias) for the location. */
    icon?: string;
}
export interface PluginWorkerHost {
    /** Plugin id injected by the worker preamble; authorises actions.send. */
    plugin?: string;
    ui?: {
        render?: (html: string) => unknown;
        setSlot?: (slot: string, html: string, opts?: SlotOptions | null) => unknown;
    };
    eaui?: {
        call?: (name: string, ...args: unknown[]) => Promise<unknown>;
    };
    actions?: {
        send?: (kind: string, plugin: string, action: string, payload?: unknown, requestId?: string) => unknown;
    };
    on?: (event: string, cb: (detail: unknown) => void) => void | (() => void);
}
export interface PluginIframeHost {
    base?: string;
    provider?: Record<string, unknown>;
    post?: (type: string, payload?: unknown) => void;
    call?: (name: string, ...args: unknown[]) => Promise<unknown>;
    on?: (event: string, cb: (detail: unknown) => void) => void;
}
export interface PluginUiDefinition {
    plugin?: string;
    /** Worker modules only: markup that replaces the plugin's own root element. */
    render?: () => string;
    /** Named slot overrides: slot id to markup producer. */
    slots?: Partial<Record<PluginSlotId, () => string>>;
    /** Sink for backend `plugin_ui_result` events and EA-UI callbacks. */
    onAction?: (event: {
        kind: string;
        action?: string;
        data?: unknown;
        ok?: boolean;
    }) => void;
}
export interface PluginSettingsRow {
    id: string;
    type: "toggle" | "select" | "text" | "number" | "textarea" | "color" | "button";
    label: string;
    desc?: string;
    key?: string;
    options?: {
        id: string;
        label: string;
    }[];
    default?: string | boolean;
    placeholder?: string;
    min?: number;
    max?: number;
    step?: number;
    rows?: number;
    action?: string;
    button_label?: string;
}
export interface PluginContribution<T = Record<string, unknown>> {
    kind: PluginContributionKind;
    spec: T;
}
/**
 * Return the worker-module host bridge (`globalThis.Encre`), or null outside a worker.
 * @returns The worker host bridge, or `null` when the SDK is not running in a worker module.
 */
export declare function workerHost(): PluginWorkerHost | null;
/**
 * Return the iframe provider host bridge (`window.encre`), or null outside an iframe.
 * @returns The iframe host bridge, or `null` when the SDK is not running in an iframe provider.
 */
export declare function iframeHost(): PluginIframeHost | null;
/**
 * Return whichever host bridge is present, preferring the worker bridge.
 * @returns The worker bridge when present, otherwise the iframe bridge, otherwise `null`.
 */
export declare function host(): PluginWorkerHost | PluginIframeHost | null;
/**
 * Whether the SDK is running inside a worker module.
 * @returns `true` when `globalThis.Encre` is present.
 */
export declare function isWorkerRuntime(): boolean;
/**
 * Whether the SDK is running inside an iframe provider.
 * @returns `true` when only `window.encre` is present (no worker bridge).
 */
export declare function isIframeRuntime(): boolean;
/**
 * Replace the plugin's own worker root element with `html`.
 * @param html The validated markup to render into the plugin root.
 * @throws When the SDK is not running in a worker module or the markup fails validation.
 */
export declare function render(html: string): void;
/**
 * Take over one first-party slot with `html`, or mount it additively.
 * @param slot The slot id to populate (see {@link PluginSlotId}).
 * @param html The validated markup to place in the slot.
 * @param opts Optional additive mount (`mode: "append"` + `anchor`).
 * @throws When no worker or iframe bridge is available or the markup fails validation.
 */
export declare function setSlot(slot: string, html: string, opts?: SlotOptions): void;
/**
 * Invoke an EA-UI method by its stable contract name.
 * @param name The stable RPC method name from the plugin UI contract.
 * @param args Arguments forwarded to the EA-UI method.
 * @returns The method result, resolved through the active host bridge.
 * @throws When no bridge is present, the method is not allowed for iframe providers, or it times out.
 */
export declare function call<T = unknown>(name: EaUiRpcName, ...args: unknown[]): Promise<T>;
export declare const actions: {
    /**
     * Send a typed action to the owning plugin's backend handler.
     * @param kind The action kind used to route the action.
     * @param action The action id to be handled by the plugin backend.
     * @param payload Optional structured payload for the action.
     * @param plugin Optional plugin id; defaults to the worker's own plugin id when available.
     * @param requestId Optional correlation id echoed back on the result frame.
     * @throws When kind or action is empty, or no host bridge is present.
     */
    send(kind: string, action: string, payload?: Record<string, unknown>, plugin?: string, requestId?: string): void;
};
/**
 * Send an action and await its `plugin_ui_result`, correlated by request id.
 *
 * `actions.send` is fire-and-forget and every UI sees every result; this
 * helper adds a correlation id so a plugin can load its own state at mount
 * time (e.g. read persisted notes) without matching on action names.
 *
 * @param kind The action kind used to route the action.
 * @param action The action id to be handled by the plugin backend.
 * @param payload Optional structured payload for the action.
 * @param opts Optional plugin id and timeout override.
 * @returns The `data` field of the matching result frame.
 * @throws When no bridge is present, the backend reports failure, or the timeout elapses.
 */
export declare function request<T = unknown>(kind: string, action: string, payload?: Record<string, unknown>, opts?: {
    plugin?: string;
    timeoutMs?: number;
}): Promise<T>;
/**
 * Subscribe to host events (`ui_result`, `contributions_changed`, `eaui_event`).
 * @param eventName The host event name to subscribe to.
 * @param cb Callback invoked with the event detail.
 * @throws When no host bridge is present.
 */
export declare function on(eventName: string, cb: (detail: unknown) => void): () => void;
/** Declarative contribution builders; each returns a validated `PluginContribution`. */
export declare const ui: {
    settingsSection(input: {
        title: string;
        icon?: string;
        rows: PluginSettingsRow[];
    }): PluginContribution;
    settingsPage(input: {
        pageId: string;
        title: string;
        icon?: string;
        rows: PluginSettingsRow[];
    }): PluginContribution;
    contextMenu(input: {
        label: string;
        surface?: string;
        icon?: string;
        danger?: boolean;
        action?: string;
    }): PluginContribution;
    searchMode(input: {
        id: string;
        label: string;
        description?: string;
        icon?: string;
    }): PluginContribution;
    theme(css: string): PluginContribution;
    override(input: {
        slot: string;
        template: string;
        priority?: number;
    }): PluginContribution;
    jsModule(input: {
        path?: string;
        code?: string;
    }): PluginContribution;
};
/**
 * Define a worker/iframe plugin UI. Worker modules call this at module scope;
 * iframe providers can use the same file (render() is skipped where the host
 * owns the document).
 * @param definition The plugin UI definition.
 * @returns The same definition, after wiring actions, render, and slots.
 * @throws When the definition is not an object.
 */
export declare function definePluginUi(definition: PluginUiDefinition): PluginUiDefinition;
```

## Interactivity and examples

The worker runtime has **no DOM**. `render()` injects sanitized HTML into the
plugin's own floating root; clicks and input changes are forwarded only for
elements carrying `data-eaui-action`:

```ts
import { actions, definePluginUi } from "../vendor/encre-plugin-ui-sdk/index.js";

definePluginUi({
  render: () => `
    <div class="ea-ui-card">
      <div class="ea-ui-row-title">Pomodoro</div>
      <button class="ea-ui-btn" data-eaui-action="start">Start</button>
      <button class="ea-ui-btn" data-eaui-action="sync">Sync</button>
    </div>`,
  onDom: (event) => actions.send("ea-plugin-pomodoro", event.action, event.payload),
  onAction: (result) => console.log("backend result", result.data),
});
```

- `data-eaui-payload` is a JSON object string; `data-eaui-value` overrides the
  value sent for an input.
- `onDom` receives `{action, payload, value, tag}`.
- Use `request(kind, action, payload)` when you need the matching backend reply.
- An iframe provider (`ui_providers`) has a real DOM instead: use
  `window.encre.post("action", {kind, action, payload, requestId})` and listen
  for `{source:"encre-plugin-host", type:"event", name:"ui_result"}`.

For markup, prefer the aliases in `EA_UI_CLASS_MAP` and the templates returned
by `plugin_api(action="contract").widgets` (card, panel, row, button, switch,
input, progress). The build step rejects unknown `ea-ui-*` classes and RPC
names.

