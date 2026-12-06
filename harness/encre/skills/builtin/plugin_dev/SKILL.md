---
name: plugin-development
description: Build or modify an Encre Agent plugin end to end. Use when the user asks to create, implement or change a plugin (tool, slash command, skill, backend action, sidebar panel, settings page or UI slot), including "番茄钟插件", "插件", "工具开发", "技能开发" and "pomodoro plugin".
aliases:
  - plugin
  - plugins
  - plugin development
  - 插件
  - 开发插件
  - 插件开发
  - 工具开发
  - 技能开发
  - 番茄钟插件
when_to_use: The user wants a new Encre Agent plugin, tool, skill package, slash command, backend integration or frontend panel/widget. Also use when changing an existing plugin.
argument_hint: what the plugin should do
context: inline
user_invocable: true
hidden: false
version: 0.5.1
author: Dunimd Team
resources: templates/*, reference/*
---

# Encre Plugin Development

This is the verified workflow. It works without a terminal: the runtime tool
returns complete files, you write them with `file_write`, and the host loads
them. Do not explore the harness/desktop source tree; the live contract is
returned by `plugin_api`.

## Rule Zero — Read the Live Contract First

Call these before writing code (one call is usually enough):

```text
plugin_api(action="contract")                     # frontend: slots, classes, RPC, widgets, runtimes, install paths
plugin_api(action="template", name="pomodoro", kind="full")  # complete working package
```

- `surface` / `manifest` / `symbol` — backend API, permissions and real signatures.
- `contract` — the frontend contract in one block (see "Frontend" below).
- `template` — ready-to-write files. `kind` is `full` (default), `backend`, `ui`, `tool` or `skill`.
- `all` — everything above; use only when you need the full dump.

Never write a manifest from memory. Never invent `manifest.json`.
Import only `encre.pluginapi` and its facade submodules
(`encre.pluginapi.tools`, `.ui`, `.runtime`, ...). `encre-plugin verify`
rejects any other `encre.*` import.

## Package Kinds and Names

The package prefix selects what the host treats the package as:

| Kind | Prefix | Files that matter |
|---|---|---|
| Full plugin | `ea-plugin-*` | `plugin.py` + `ui/panel.html` (sidebar iframe) |
| Backend only | `ea-plugin-*` | `plugin.py` (tools/commands/WS) |
| Frontend worker | `ea-plugin-*` | `plugin.py` + `ui/src/index.ts` → `ui/plugin.js` |
| Tool package | `ea-tool-*` | `plugin.py` + `tool.py` + `skills/tool-<name>.md` |
| Skill package | `ea-skill-*` | `plugin.py` + `skills/<name>/SKILL.md` |

Every package has:

```text
<dist>/
  pyproject.toml                 # entry point ea.plugins = "<module>.plugin:create_plugin"
  <module>/__init__.py
  <module>/plugin.py             # PluginManifest is a class attribute; create_plugin()
  <module>/ui/...                # optional
  <module>/skills/...            # optional
  README.md
```

If a shell is available, the CLI writes the same files:

```bash
encre-plugin init pomodoro --kind full      # -> ea-plugin-pomodoro
encre-plugin init pomodoro --kind tool      # -> ea-tool-pomodoro
encre-plugin init pomodoro --kind skill     # -> ea-skill-pomodoro
```

Do not pass an `ea-` prefix; it is stripped and the correct prefix is applied.
`--kind full` is a working 25/5 timer and needs no frontend build.

## Tool Authoring

A tool is one object returned from `get_tools()` (or registered through
`context.tools.register`). Use `build_tool` — it produces the real
`EncreTool` with prompt metadata:

```python
from encre.pluginapi import build_tool, dumps

async def _execute(query: str = "", **_: object) -> str:
    return dumps({"ok": True, "query": query})

def create_tool():
    return build_tool(
        name="my_tool",
        description="One sentence telling the model exactly when to call this.",
        input_schema={
            "type": "object",
            "properties": {"query": {"type": "string", "description": "What to act on."}},
            "required": [],
        },
        execute=_execute,
        category="general",
        triggers=["my tool", "my_tool"],
        is_readonly=lambda _input: True,
        is_concurrency_safe=lambda _input: True,
    )
```

Rules:

- `execute` is `async def execute(**kwargs) -> str`. Return a string, normally
  `dumps(...)` (JSON); the host truncates very large results.
- `input_schema` is a real JSON Schema; put descriptions on every property.
- Declare the tool name in `manifest.provides_tools` and return it from
  `get_tools()`. Both are checked.
- Optional UI metadata: `ui=ui_dict(icon="wrench", label="My Tool", card="item", result="json").as_dict()`.
- A legacy class with `name`, `description`, `input_schema` and
  `async execute` is still accepted, but new tools should use `build_tool`.
- A tool package also ships `skills/tool-<name>.md` so the model can load a
  usage guide before calling it.

## Skill Authoring

A skill package is data + a thin manifest. The harness discovers
`<module>/skills/<skill>/SKILL.md` automatically; no `get_skills()` method is
required.

```python
manifest = PluginManifest(
    name="ea-skill-my-skill",
    ...,
    permissions=[],
    provides_skills=["my-skill"],
)
```

`SKILL.md` frontmatter (parsed by the host):

```yaml
---
name: my-skill
description: One sentence describing the task and when to trigger it.
aliases: [my skill, 我的技能]
when_to_use: The user asks for ...
argument_hint: what to act on
user_invocable: true
context: inline        # inline (default) or fork
resources: references/*, templates/*
---
```

Body = the workflow (goal, numbered procedure, rules). Put long material in
`references/*.md`; `resources:` appends those files to the prompt when the
skill is activated, capped at 128 KB. Keep the body under ~16 KB because only
the first 16 KB is injected when activated.

A flat guide for a tool is `<module>/skills/tool-<name>.md` with the same
frontmatter (`name: tool-<name>`) and no subdirectory.

## Frontend

Two mechanisms; choosing the wrong one is why "nothing appears".

### A. Full panel — `ui_providers` (recommended for a Pomodoro)

Declare it in the manifest (preferred) or register at activation:

```python
contributes={
    "ui_providers": [{
        "name": "pomodoro-panel",
        "title": "Pomodoro",
        "description": "25/5 focus timer",
        "entry_point": "ui/panel.html",
        "mount_point": "sidebar",
    }]
}
```

Mount points: `sidebar`, `panel`, `chat-overlay`, `settings`, `search`,
`agents`. `entry_point` must be an HTML file (a `.js` file will not run as a
document). The panel runs in a sandboxed iframe with real DOM and
`window.encre`:

```js
window.encre.post("action", {
  kind: "ea-plugin-pomodoro",   // your distribution name
  action: "start",
  payload: { minutes: 25 },
  requestId: String(Date.now()),
});
```

The backend handles it with `context.ws_handlers.register("plugin_ui_action", handler)`.
The handler returns `{"ok": True, "data": {...}}`; the iframe receives
`{source: "encre-plugin-host", type: "event", name: "ui_result", detail: result}`.
Use that to load persisted state or confirm an action.

### B. Slot/widget — `ui_contributions` + `js_module`

Use this to decorate an existing surface instead of mounting a panel:

```python
permissions=["ui:register"],
contributes={"ui_contributions": [
    {"kind": "js_module", "spec": {"path": "ui/plugin.js"}},
]},
```

```ts
import { definePluginUi, actions } from "../vendor/encre-plugin-ui-sdk/index.js";

definePluginUi({
  render: () => `<div class="ea-ui-card">
      <div class="ea-ui-row-title">Pomodoro</div>
      <button class="ea-ui-btn" data-eaui-action="start">Start</button>
    </div>`,
  slots: { "assist.board": () => `<div class="ea-ui-card">25:00</div>` },
  onDom: (event) => actions.send("ea-plugin-pomodoro", event.action, event.payload),
  onAction: (result) => { /* result.data from the backend */ },
});
```

`render()`/`setSlot()` inject sanitized HTML into the plugin's own root or a
registered slot. There is no DOM in the worker, so attach behaviour with
`data-eaui-action` + `onDom` (the host forwards clicks/input/change as
`{action, payload, value, tag}`). Do not use inline `onclick`; the sanitizer
strips it. Slot ids: `assist.board`, `session.row`, `model.provider-row`,
`market.card`, `market.detail`, `chat.tool.card`.

`plugin_api(action="contract")` lists every `ea-ui-*` class, RPC name, widget
markup and the iframe allowlist. Use those names verbatim; the CLI build
rejects unknown classes/RPC names.

## Backend Surfaces

Declare every token in `manifest.permissions`; undeclared surfaces fail closed.

| Need | Permission | API |
|---|---|---|
| Model-callable tool | `tools:register` | `get_tools()` / `context.tools.register(tool)` |
| Slash command | `commands:register` | `context.commands.register({name, description, handler})` |
| Frontend actions | `ws:register` | `context.ws_handlers.register("plugin_ui_action", handler)` |
| Full panel / slots | `ui:register` | manifest `contributes`, or `context.ui_providers.register(...)` |
| Persistent state | none | `context.state.get/set/delete/keys/snapshot` |
| Push to clients | none | `context.broadcast.send("plugin_<name>_event", payload)` |
| HTTP route | `http:register` | `context.http_routes.register("GET", "/plugins/x", handler)` |
| Background lifecycle | `lifecycle:register` | `context.lifecycle.register(...)` |

Handler shapes:

- Slash command: `async def handler(args: str, **_) -> str`.
- UI action: `async def handler(action: str, payload: dict) -> dict` returning
  `{"ok": True, "data": ...}`.
- `on_activate(context)` may receive `None` in manifest-only mode: return early.
- The generated `full`/`backend`/`ui` manifests set `allow_local=True`. Host-side
  surfaces (`commands`, `ws_handlers`, `ui_providers` runtime objects) do not
  cross the process boundary, so a package that uses them must run in-process.
  Drop the flag only if the plugin has no host-side surfaces.
- `context.state` is per-plugin, JSON-only and survives restarts. Persist timer
  phase/remaining/completed there, not only in memory.

## Build, Install, Verify

No-build path (works when the terminal is unavailable):

1. `plugin_api(action="template", ...)` → write every returned file with
   `file_write` under `<dist>/`.
2. Copy the directory to `<data_root>/plugins/<dist>/`. The exact path is in
   `plugin_api(action="contract").paths.plugins_dir`; honor `ENCRE_DATA_DIR`
   when the host sets it.
3. `manage(action="plugin_restart")` re-scans packages and reactivates the
   previously active set plus any newly discovered package. Bundled plugins
   that were lazy stay lazy, so this is no longer a full catalogue cold start.
4. **Confirm activation explicitly**:
   `manage(action="plugin_activate", name="<dist>")`. It is required when the
   manifest uses `activation="manual"`, after a PENDING approval, and it is the
   only proof the plugin is live. A registered-but-inactive user plugin
   silently contributes no tools, slash command, panel or skills; a restart is
   not a substitute for checking the result.
5. Verify: `manage(action="discover", query="<dist>")` and confirm the tool is
   listed; then open the panel. If activation reports PENDING, approve it with
   `manage(action="plugin_install", name="<dist>")`, then activate again.
6. If the panel still does not appear after activation, use
   `manage(action="plugin_reload", name="<dist>")` and re-check.

Build path (the wheel still has to be installed into the host and activated):

```bash
encre-plugin build <dist>     # policy check + UI compile + wheel/sdist
encre-plugin verify <dist>    # isolated install + entry point smoke test
```

`build` compiles `ui/src/index.ts` to `ui/plugin.js` and rejects unknown
`ea-ui-*` classes / RPC names. Never hand-edit `ui/plugin.js`.

`plugin_install` is **not** a local package installer: it only confirms a
third-party plugin that discovery marked PENDING. Use the copy +
`plugin_restart` + `plugin_activate` path for a package you just authored.

## Pomodoro Acceptance Checklist

- `plugin_api(action="template", name="pomodoro", kind="full")` files written
  unchanged except for names/behaviour.
- Manifest: `tools:register`, `commands:register`, `ws:register`, `ui:register`;
  `provides_tools` matches `get_tools()`.
- Tool `pomodoro` supports `status`, `start`, `pause`, `reset`, `complete`,
  `configure` and returns JSON.
- `/pomodoro` slash command responds.
- `plugin_ui_action` handles `status`, `start`, `pause`, `reset`, `complete`,
  `configure`, `sync`.
- `ui/panel.html` is mounted at `mount_point="sidebar"` and actually counts
  down (Start/Pause/Reset work; no build needed).
- State survives a reload via `context.state`.
- `manage(action="plugin_restart")` registers the package, then
  `manage(action="plugin_activate", name="ea-plugin-pomodoro")` activates it.
- `manage(action="discover", query="pomodoro")` shows the activated tool, and
  the sidebar panel renders.

## Pitfalls

- Inventing `manifest.json`; the manifest is `PluginManifest` in `plugin.py`.
- Passing `ea-tool-*` to `init --kind full`; the prefix follows `--kind`.
- Pointing a `ui_providers.entry_point` at `.js`; providers load HTML.
- Expecting `ui_contributions` to create a sidebar panel; use `ui_providers`.
- Using `onclick` in worker HTML; use `data-eaui-action` + `onDom`.
- Forgetting a permission token: registration is silently blocked.
- Keeping timer state only in memory; persist through `context.state`.
- Declaring a tool in `provides_tools` but not returning it from `get_tools()`.
- Editing `ui/plugin.js`; edit `ui/src/index.ts` and rebuild.
- Importing `encre.plugins.*`; use `encre.pluginapi` only.
