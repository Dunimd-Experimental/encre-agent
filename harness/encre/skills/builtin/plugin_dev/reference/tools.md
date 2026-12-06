# Tool authoring reference

A plugin exposes model-callable tools from `get_tools()` (or
`context.tools.register`). Build them with the live factory:

```python
from encre.pluginapi import build_tool, dumps, ui_dict

async def execute(query: str = "", **_: object) -> str:
    return dumps({"ok": True, "query": query})

def create_tool():
    return build_tool(
        name="my_tool",
        description="One sentence: what it does and exactly when to call it.",
        input_schema={
            "type": "object",
            "properties": {"query": {"type": "string", "description": "What to act on."}},
            "required": [],
        },
        execute=execute,
        category="general",
        triggers=["my tool", "my_tool"],
        is_readonly=lambda _input: True,
        is_concurrency_safe=lambda _input: True,
        ui=ui_dict(icon="wrench", label="My Tool", card="item", result="json").as_dict(),
    )
```

## Contract

- `execute` is `async def execute(**kwargs) -> str`. Return a string, normally
  `dumps(payload)`.
- `input_schema` is JSON Schema; describe every property.
- The tool name must appear in `manifest.provides_tools` and be returned by
  `get_tools()`; `encre-plugin verify` checks both.
- `is_readonly` / `is_concurrency_safe` accept either a bool or a callable of
  the input. Mark read-only tools read-only so parallel calls are allowed.
- Large results are truncated by the host; return the useful summary first.
- Tool errors should return `dumps({"ok": False, "error": "..."})` rather than
  raising, unless the failure must abort the turn.

## Optional prompt metadata

`build_tool` also accepts `intents`, `semantic_type` (`read`, `write`,
`search`, `execute`, `network`), `cost_level`, `retryability`,
`safe_fallback`, `max_result_size_chars`, `source`, `always_available`,
`validate_input`, `should_defer`. Set only what changes model behaviour.

## Package shape for `ea-tool-*`

```text
ea-tool-<name>/
  pyproject.toml
  ea_tool_<name>/{__init__.py,plugin.py,tool.py,skills/tool-<name>.md}
  README.md
```

`plugin.py` imports `.tool.create_tool`, lists the tool in
`provides_tools`, sets `permissions=["tools:register"]`, and returns it from
`get_tools()`. The flat `skills/tool-<name>.md` guide is auto-loaded when the
model uses the tool.
