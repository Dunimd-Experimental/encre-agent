"""Complete plugin skeleton: tool + slash command + UI action + sidebar panel.

Rename ``ea_tool_<name>`` and ``<name>`` to the real plugin name, then fill in
the behaviour marked TODO. Everything else is the verified host contract:
keep the manifest shape, the entry point name and the method signatures.
"""

from __future__ import annotations

from typing import Any

from encre.pluginapi import EncrePlugin, PluginManifest, PluginSource

# TODO: rename the module and the plugin name together (hyphens in the package
# name, underscores in the Python module name).
PLUGIN_NAME = "ea-plugin-<name>"


class _TimerTool:
    """A model-callable tool: name + description + input_schema + execute()."""

    name = "timer_start"
    description = "Start a countdown timer for the given number of minutes."
    input_schema = {
        "type": "object",
        "properties": {
            "minutes": {"type": "integer", "description": "Length in minutes."},
        },
        "required": ["minutes"],
    }

    def __init__(self, plugin: "_TimerPlugin") -> None:
        self._plugin = plugin

    async def execute(self, **kwargs: Any) -> str:
        minutes = int(kwargs.get("minutes", 25))
        self._plugin.start(minutes)
        return f"timer started for {minutes} minutes"


class _TimerPlugin(EncrePlugin):
    _context: Any = None

    manifest = PluginManifest(
        name=PLUGIN_NAME,
        display_name="Timer",
        icon="timer",
        version="0.1.0",
        description="Countdown timer with a sidebar panel.",
        author="you",
        license="Apache-2.0",
        source=PluginSource.INSTALLED,
        tier="user",
        # One token per surface you use; an undeclared surface is blocked.
        permissions=[
            "tools:register",
            "commands:register",
            "ws:register",
            "ui:register",
        ],
        provides_tools=["timer_start"],
    )

    def __init__(self) -> None:
        self._tool = _TimerTool(self)

    def get_tools(self) -> list:
        return [self._tool]

    def on_activate(self, context: Any = None) -> None:
        if context is None:
            return
        self._context = context
        context.commands.register({
            "name": "timer",
            "description": "Timer: start <minutes> | status | reset",
            "handler": self._on_command,
        })
        context.ws_handlers.register("plugin_ui_action", self._on_ui_action)
        context.ui_providers.register({
            "name": PLUGIN_NAME,
            "title": "Timer",
            "description": "Countdown timer",
            "entry_point": "ui/panel.html",
            "mount_point": "sidebar",
        })

    # --- behaviour ---------------------------------------------------------

    def start(self, minutes: int) -> dict[str, Any]:
        state = {"minutes": minutes, "remaining": minutes * 60, "running": True}
        self._set_state(state)
        return state

    def status(self) -> dict[str, Any]:
        context = self._context
        if context is None:
            return {"running": False, "remaining": 0}
        return dict(context.state.get("timer", {}) or {})

    async def _on_command(self, args: str, **_: Any) -> str:
        parts = (args or "").split()
        action = parts[0] if parts else "status"
        if action == "start":
            minutes = int(parts[1]) if len(parts) > 1 else 25
            self.start(minutes)
            return f"timer started for {minutes} minutes"
        if action == "reset":
            self._set_state({"minutes": 0, "remaining": 0, "running": False})
            return "timer reset"
        state = self.status()
        return f"remaining {state.get('remaining', 0)}s"

    async def _on_ui_action(self, action: str, payload: dict[str, Any]) -> dict[str, Any]:
        """UI -> backend. Reply with {"ok": True, "data": {...}}."""
        if action == "start":
            return {"ok": True, "data": self.start(int(payload.get("minutes", 25)))}
        if action == "reset":
            self._set_state({"minutes": 0, "remaining": 0, "running": False})
            return {"ok": True, "data": self.status()}
        return {"ok": True, "data": self.status()}

    def _set_state(self, timer: dict[str, Any]) -> None:
        context = self._context
        if context is not None:
            context.state.set("timer", timer)


def create_plugin() -> _TimerPlugin:
    """Entry point named in pyproject.toml: must return the plugin instance."""
    return _TimerPlugin()
