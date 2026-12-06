#!/usr/bin/env python3

# Copyright © 2025-2026 Wenze Wei. All Rights Reserved.
#
# This file is part of Encre.
# The Encre project belongs to the Dunimd Team.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# You may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
#
# DISCLAIMER: Users must comply with applicable AI regulations.
# Non-compliance may result in service termination or legal liability.

import importlib
import importlib.metadata
import importlib.util
import threading
import time
from collections.abc import Callable
from pathlib import Path
from typing import Any

from encre.kernel.services import get_store
from encre.logging_config import get_logger
from encre.plugins._deps import (
    _dependency_satisfied,  # noqa: F401  (re-exported for `from encre.plugins.registry import ...`)
    _engine_satisfied,
    _parse_dependency,  # noqa: F401  (re-exported for `from encre.plugins.registry import ...`)
    _version_tuple,  # noqa: F401  (re-exported for `from encre.plugins.registry import ...`)
)
from encre.plugins.activation import PluginActivation
from encre.plugins.discovery import PluginDiscovery
from encre.plugins.guard import absorb
from encre.plugins.host import PluginHost
from encre.plugins.manifest import (
    DeclarativePlugin as _DeclarativePlugin,
)
from encre.plugins.resources import PluginResources, _source_priority
from encre.plugins.transport import (
    PluginTransport,
)
from encre.plugins.types import EncrePlugin, PluginManifest, PluginSource, PluginState
from encre.storage.io import read_json, write_json

logger = get_logger("encre.plugins")

_ENTRY_POINT_GROUP = "encre.plugins"
_EA_ENTRY_POINT_GROUP = "ea.plugins"


def manifest_is_builtin(manifest: Any) -> bool:
    """True when *manifest* belongs to a plugin shipped inside the harness.

    Built-in plugins are distributed with ``encre-harness`` and marked
    ``source=MANDATORY`` / ``tier="mandatory"``: the host may reload them
    after an upgrade but must never uninstall, disable or modify them.
    """
    if manifest is None:
        return False
    return (
        getattr(manifest, "source", None) is PluginSource.MANDATORY
        or getattr(manifest, "tier", "user") == "mandatory"
    )


#: Resolved once per process: ``register()`` consulted this for every
#: discovered plugin, and each call re-read + re-parsed ``pyproject.toml``
#: (hundreds of redundant disk reads on a single startup).
_HARNESS_VERSION_CACHE: str | None = None

#: Entry points for the current discovery pass.  The two discovery methods
#: ask for different groups, and each ``entry_points()`` call re-scans every
#: installed distribution; one scan is shared and reset at the start of each
#: :meth:`PluginRegistry.discover_all` so new installs are still seen.
_ENTRY_POINTS_CACHE: list[Any] | None = None



def _harness_version() -> str:
    """Return the running harness version (resolved once per process)."""
    global _HARNESS_VERSION_CACHE
    if _HARNESS_VERSION_CACHE is None:
        _HARNESS_VERSION_CACHE = _resolve_harness_version()
    return _HARNESS_VERSION_CACHE


def _resolve_harness_version() -> str:
    """Resolve the running harness version.

    Source checkouts are authoritative: their ``pyproject.toml`` always
    matches the running code, while pip metadata (``encre-harness``) can go
    stale after code updates without a reinstall -- a stale version made the
    plugin engine gate reject every plugin, silently dropping tools like
    ``memory_*`` from sessions.  Resolution order: source ``pyproject.toml``
    -> installed ``encre-harness`` distribution -> ``"0.0.0"``.
    """
    pyproject = Path(__file__).resolve().parents[2] / "pyproject.toml"
    try:
        import tomllib

        with open(pyproject, "rb") as f:
            data = tomllib.load(f)
        version = str(data.get("project", {}).get("version", "")).strip()
        if version:
            return version
    except Exception:
        pass
    try:
        return importlib.metadata.version("encre-harness")
    except Exception:
        return "0.0.0"







class _HybridPlugin:
    """Code plugin layered with the declarative views of its JSON manifest.

    When real code replaces a declarative shell on the lazy-activation
    path, JSON-only declarations would be lost: ``contributes.skills`` in
    particular has no code-side equivalent (``get_skills()`` on a plain
    code class returns nothing, while the shell read the SKILL.md files
    from disk).  The wrapper forwards the lifecycle and capability hooks
    to the code plugin and serves commands/templates/skills from the JSON
    manifest.
    """

    def __init__(self, code: Any, json_manifest: Any, plugin_dir: Path) -> None:
        self._code = code
        self._declarative = _DeclarativePlugin(json_manifest, plugin_dir)

    @property
    def manifest(self) -> Any:
        return self._code.manifest

    # Declarative views (JSON manifest is authoritative here)
    def get_skills(self) -> list[Any]:
        return absorb(self._declarative.get_skills, default=[], context="hybrid get_skills")

    def get_commands(self) -> list[Any]:
        return absorb(self._declarative.get_commands, default=[], context="hybrid get_commands")

    def get_templates(self) -> list[Any]:
        return absorb(self._declarative.get_templates, default=[], context="hybrid get_templates")

    # Code views
    def get_tools(self) -> list[Any]:
        return absorb(self._code.get_tools, default=[], context="hybrid get_tools")

    def get_hooks(self) -> list[Any]:
        return absorb(self._code.get_hooks, default=[], context="hybrid get_hooks")

    def get_backends(self) -> list[Any]:
        return absorb(self._code.get_backends, default=[], context="hybrid get_backends")

    def get_context_providers(self) -> list[Any]:
        return absorb(
            self._code.get_context_providers,
            default=[],
            context="hybrid get_context_providers",
        )

    def get_ui_providers(self) -> list[Any]:
        return absorb(self._code.get_ui_providers, default=[], context="hybrid get_ui_providers")

    def get_gateway_adapters(self) -> list[Any]:
        return absorb(
            self._code.get_gateway_adapters,
            default=[],
            context="hybrid get_gateway_adapters",
        )

    def get_memory_stores(self) -> list[Any]:
        return absorb(self._code.get_memory_stores, default=[], context="hybrid get_memory_stores")

    def get_tool_meta(self) -> list[dict[str, Any]]:
        return absorb(self._code.get_tool_meta, default=[], context="hybrid get_tool_meta")

    def on_activate(self, context: Any) -> None:
        return self._code.on_activate(context)

    def on_deactivate(self) -> None:
        return self._code.on_deactivate()


class PluginRegistry(PluginResources, PluginActivation, PluginDiscovery):
    """Discovers, loads, and manages lifecycle of encre plugins.

    Discovery order (later overrides earlier):
    1. Bundled plugins (encre/plugins/bundled/)
    2. pip-installed plugins (entry point: encre.plugins)
    3. EA extension packages (entry point: ea.plugins)
    4. Project-local plugins (./.encre/plugins/)
    5. User-local plugins (<data_root>/plugins/)
    """

    def __init__(self) -> None:
        self._plugins: dict[str, EncrePlugin] = {}
        self._manifests: dict[str, PluginManifest] = {}
        # Explicit lifecycle state per plugin (see PluginState).  ``_failed``
        # holds the error text for plugins whose state is FAILED.
        self._states: dict[str, PluginState] = {}
        self._failed: dict[str, str] = {}
        # The registry's own PluginHost: a single capability object that
        # captures every plugin side-effect registered through its
        # context during auto-activation.  The embedding server reads
        # ws_handlers, http_routes and lifecycle hooks from here.
        self._host: PluginHost | None = None
        # Reversible side-effect undo stacks (LIFO rollback on deactivate)
        self._undo_stack: dict[str, list] = {}
        # Lazy plugins: name -> (plugin_dir, source, manifest); code is
        # only imported when an activation event fires (Task 9.4)
        self._lazy: dict[str, tuple[Path, PluginSource, PluginManifest]] = {}
        # Already-instantiated plugins held dormant for event activation:
        # EA packages import their code at discovery, so their
        # ``activation_events`` can only defer *activation*, not import.
        # Cleared per-name when activate() runs.
        self._lazy_registered: set[str] = set()
        # Third-party plugins awaiting user confirmation: name ->
        # {"loader": callable, "pkg": EaPackageInfo | None}.  Their code is
        # NOT imported at discovery time (dynamic authorisation): an inert
        # shell built from static metadata is registered instead, and the
        # real module is only imported by :meth:`confirm_activation`.
        self._pending: dict[str, dict[str, Any]] = {}
        # Names queued by the hot-reloader to re-activate after the next
        # discover_all() (non-mandatory plugins that were active before).
        self._reactivate_queue: set[str] = set()
        # Distributed plugin transports (name -> PluginTransport).
        # Populated during activate() when manifest.transport != "local".
        self._transports: dict[str, PluginTransport] = {}
        # Tool metadata cache: avoids re-calling get_tools() / RPC on
        # every get_all_tools() invocation.
        self._tool_cache: list[Any] | None = None
        self._core_tool_cache: list[Any] | None = None
        self._deferred_tool_cache: list[Any] | None = None
        #: Collision-resolved ``(manifest, owner, tool)`` triples, built once
        #: per cache epoch by :meth:`_resolve_tools`.
        self._resolved_tools: list[tuple[PluginManifest, str, Any]] | None = None
        self._skill_cache: list[Any] | None = None
        self._hook_cache: dict[str, list[Any]] | None = None
        self._backend_cache: dict[str, type[Any]] | None = None
        # Declarative contributions parsed from the manifest at activation:
        # plugin name -> [{event, handler, handler_ref, priority, timeout}]
        # and plugin name -> {backend_name: class}.
        self._decl_hooks: dict[str, list[dict[str, Any]]] = {}
        self._decl_backends: dict[str, dict[str, type[Any]]] = {}
        # S6-S9: extension surface caches
        self._context_cache: list[Any] | None = None
        self._ui_cache: list[Any] | None = None
        self._gateway_cache: list[Any] | None = None
        self._memory_cache: list[Any] | None = None
        self._tool_meta_cache: list[Any] | None = None
        # Installed-ledger memo: ``installed.json`` was re-read from disk on
        # every snapshot_states()/is_plugin_disabled() call.  Validated by
        # the file's ``st_mtime_ns`` so external edits are still picked up;
        # invalidated (mtime reset) by every local write.
        self._ledger_mtime: int | None = None
        self._ledger_cache: dict[str, dict[str, Any]] = {}
        # Package presence is stable until its parent directory changes.  A
        # snapshot stats each shared parent once instead of every plugin.
        self._presence_cache: dict[str, tuple[tuple[int, int, int], bool]] = {}
        # tool_owner memo: the permission hot path used to re-scan every
        # activated plugin's tool list on each lookup.  Rebuilt on
        # :meth:`_invalidate_cache` (activate/deactivate/register).
        self._owner_map: dict[str, str] | None = None
        # Per-plugin activation mutexes: the ACTIVATED check inside
        # :meth:`activate` and the state flip at its end are not atomic,
        # so two racing callers (auto wave + manual) could both run
        # ``on_activate`` and double-register every contribution.
        self._activation_locks: dict[str, threading.RLock] = {}
        self._activation_locks_guard = threading.Lock()
        # Change listeners (agent reload hooks).  Notified only on real
        # registration / activation changes -- never on ledger writes, which
        # fire repeatedly during an install.
        self._change_listeners: list[Callable[[], None]] = []
        self._change_listeners_lock = threading.Lock()
        # Re-entrancy guard: a listener reload may re-activate plugins and
        # fire another notification; nested notifications are dropped.
        self._notifying_change = False

    def _activation_lock(self, name: str) -> threading.RLock:
        """Return the per-plugin activation mutex (created on first use)."""
        lock = self._activation_locks.get(name)
        if lock is None:
            with self._activation_locks_guard:
                lock = self._activation_locks.get(name)
                if lock is None:
                    lock = threading.RLock()
                    self._activation_locks[name] = lock
        return lock

    def add_change_listener(self, listener: Callable[[], None]) -> None:
        """Register a callback fired after the plugin set changes.

        Listeners are invoked with no arguments after a plugin is registered,
        activated, deactivated or removed, so an embedding agent can resync
        its live contributions (tools, MCP servers, ...) in the same turn.
        Duplicate registrations are ignored.
        """
        with self._change_listeners_lock:
            if listener not in self._change_listeners:
                self._change_listeners.append(listener)

    def remove_change_listener(self, listener: Callable[[], None]) -> None:
        """Unregister a callback previously added with :meth:`add_change_listener`."""
        with self._change_listeners_lock:
            try:
                self._change_listeners.remove(listener)
            except ValueError:
                pass

    def _notify_plugins_changed(self) -> None:
        """Notify listeners that the plugin set changed.

        The listener list is copied before dispatch so a listener may add or
        remove listeners safely.  A failing listener is logged and never
        propagates into the lifecycle method that triggered the notification.
        Re-entrant notifications (a listener reload re-activating plugins) are
        dropped so one outer change produces exactly one notification per
        listener.
        """
        if self._notifying_change:
            return
        with self._change_listeners_lock:
            listeners = list(self._change_listeners)
        if not listeners:
            return
        self._notifying_change = True
        try:
            for listener in listeners:
                try:
                    listener()
                except Exception as exc:
                    logger.warning("Plugin change listener failed: %s", exc, exc_info=True)
        finally:
            self._notifying_change = False

    @property
    def count(self) -> int:
        return len(self._plugins)

    @property
    def active_count(self) -> int:
        return sum(1 for s in self._states.values() if s == PluginState.ACTIVATED)

    def plugin_state(self, name: str) -> PluginState | None:
        """Return the explicit lifecycle state of a plugin, or ``None``."""
        return self._states.get(name)

    @property
    def host(self) -> PluginHost:
        """The registry-owned plugin host.

        All plugins auto-activated by this registry register their side
        effects (tools, ws_handlers, http_routes, lifecycle hooks, ...)
        into this host, so an embedding server can read them back after
        :meth:`discover_all` / warmup without re-activating anything.
        """
        if self._host is None:
            self._host = PluginHost()
        return self._host

    def attach_host(self, host: PluginHost) -> None:
        """Attach an application-owned PluginHost (e.g. the server's).

        Must be called *before* :meth:`discover_all` so auto-activation
        registers plugin side effects into the embedding application's
        host rather than a private one.  This is how the server surfaces
        (ws_handlers / http_routes / lifecycle / gateway adapters ...)
        become populated.
        """
        self._host = host

    #: Host of the most recently loaded agent (set by ``Agent``).  The
    #: prompt phase reads context providers from here *and* from the
    #: shared host, because plugins activated on either path register
    #: into their respective host.
    agent_host: PluginHost | None = None

    def default_host_dict(self) -> dict[str, Any]:
        """Build the surface→host mapping for the registry's own host."""
        return self.host.build_host_dict()

    def pending_lazy(self) -> list[str]:
        """Return names of plugins waiting for an activation event."""
        return sorted(set(self._lazy) | self._lazy_registered)

    def register(self, plugin: EncrePlugin) -> None:
        """Register a plugin instance directly.

        The manifest's engine requirement (``engines["encre"]`` /
        ``min_ea_version``) is validated against the running harness version
        *before* registration: an incompatible plugin is recorded as FAILED
        and never becomes activatable.
        """
        name = plugin.manifest.name
        if not _engine_satisfied(plugin.manifest.encre_engine, _harness_version()):
            reason = (
                f"requires harness {plugin.manifest.encre_engine}, "
                f"running {_harness_version()}"
            )
            logger.warning("Plugin {!r} rejected: {}", name, reason)
            self._failed[name] = reason
            self._states[name] = PluginState.FAILED
            return
        existing = self._plugins.get(name)
        if existing is not None:
            # Respect discovery priority: keep the higher-priority source.
            # Equal priority keeps the existing registration — discovery
            # order (directory scan before entry points) wins.
            existing_source_priority = _source_priority(existing.manifest.source)
            new_source_priority = _source_priority(plugin.manifest.source)
            if new_source_priority <= existing_source_priority:
                # New source is not higher priority — skip
                return
        self._plugins[name] = plugin
        self._manifests[name] = plugin.manifest
        # A (re-)registered instance is not activated yet, even if a plugin
        # with the same name was active before — activation is explicit.
        # Plugins declaring ``activation_events`` stay dormant (LAZY) until
        # a matching event fires via emit_activation_event(); auto-activation
        # paths skip them.
        if plugin.manifest.activation_events:
            self._states[name] = PluginState.LAZY
            self._lazy_registered.add(name)
        else:
            self._states[name] = PluginState.DISCOVERED
        self._failed.pop(name, None)
        self._notify_plugins_changed()

    def unregister(self, name: str) -> bool:
        """Remove a plugin from the registry and deactivate it if needed."""
        if self._states.get(name) == PluginState.ACTIVATED:
            self.deactivate(name)
        self._pending.pop(name, None)
        removed = self._plugins.pop(name, None) is not None
        self._manifests.pop(name, None)
        self._failed.pop(name, None)
        self._states.pop(name, None)
        self._lazy_registered.discard(name)
        if self._decl_hooks.pop(name, None) or self._decl_backends.pop(name, None):
            self._invalidate_cache()
        if removed:
            self._notify_plugins_changed()
        return removed

    def get(self, name: str) -> EncrePlugin | None:
        """Return the registered plugin with the given name, or None."""
        return self._plugins.get(name)

    def get_manifest(self, name: str) -> PluginManifest | None:
        """Return the manifest for a registered plugin, or None."""
        return self._manifests.get(name)

    def is_builtin(self, name: str) -> bool:
        """True when *name* identifies a non-removable built-in plugin."""
        return manifest_is_builtin(self.get_manifest(name))

    def list_all(self) -> list[PluginManifest]:
        """Return manifests for every registered plugin."""
        return list(self._manifests.values())

    def list_activated(self) -> list[str]:
        """Return the sorted names of currently activated plugins."""
        return sorted(
            name for name, state in self._states.items() if state == PluginState.ACTIVATED
        )

    def list_failed(self) -> dict[str, str]:
        """Return a mapping of plugin name to the error that caused load failure."""
        return dict(self._failed)

    def _present_on_disk(
        self,
        manifest: PluginManifest,
        parent_stamps: dict[str, tuple[int, int, int]] | None = None,
    ) -> bool:
        """True when *manifest* describes a package that is really on disk.

        The ledger only records what the market installed, so it can never
        answer "is this plugin present on this machine": the 247 vendor
        packages and every entry-point/pip install live on disk WITHOUT a
        record, and a record can outlive its directory.  Presence is
        therefore read from the package itself — the scanned ``pkg_dir``
        when discovery found one, else the source that produced the
        manifest (bundled / installed / project / user are all disk- or
        distribution-backed; only the hardcoded ``mandatory`` core has no
        package of its own).
        """
        pkg_dir = str(getattr(manifest, "pkg_dir", "") or "")
        if pkg_dir:
            path = Path(pkg_dir)
            if parent_stamps is None:
                return path.is_dir()
            parent = str(path.parent)
            stamp = parent_stamps.get(parent)
            if stamp is None:
                try:
                    info = path.parent.stat()
                    stamp = (info.st_mtime_ns, info.st_size, info.st_ino)
                except OSError:
                    stamp = (0, 0, 0)
                parent_stamps[parent] = stamp
            cached = self._presence_cache.get(pkg_dir)
            if cached is not None and cached[0] == stamp:
                return cached[1]
            present = path.is_dir()
            self._presence_cache[pkg_dir] = (stamp, present)
            return present
        return manifest.source is not PluginSource.MANDATORY

    def snapshot_states(self) -> list[dict[str, Any]]:
        """Return a JSON-friendly lifecycle snapshot of every registered plugin.

        Each entry carries ``name``, ``version``, ``tier``, ``source``,
        ``state``, ``installed`` and ``enabled`` — this is the payload
        broadcast to the frontend as the ``plugin_changed`` frame after a hot
        reload or lifecycle change.

        ``installed`` is presence, not bookkeeping: the plugin has a package
        on this machine (see :meth:`_present_on_disk`) and is not a PENDING
        shell awaiting the user's authorisation.  ``enabled`` is the ledger's
        switch — an absent record means "nobody ever disabled it", so
        everything on disk reads as enabled until the user says otherwise.
        Ledger membership alone no longer decides ``installed``: it used to,
        which made the market's "Installed" tab empty on a machine holding
        hundreds of working plugins, because only market/zip installs are
        recorded.

        The author contact block (``author``/``email``/``homepage``/
        ``repository``/``docs``) rides along so the desktop fault card can
        point the user at the plugin's own support channel without a second
        round-trip.  Empty strings are dropped, so an undeclared contact
        simply does not appear on the wire.
        """
        ledger = self._load_installed_ledger()
        snapshot: list[dict[str, Any]] = []
        parent_stamps: dict[str, tuple[int, int, int]] = {}
        for name, manifest in self._manifests.items():
            rec = ledger.get(name)
            state = self._states.get(name, PluginState.DISCOVERED)
            # Presence on this machine — what the market's "Installed" tab
            # and the fault card mean by "installed".  A PENDING shell is not
            # installed yet: its code was never imported and the user may
            # still deny it.
            present = state is not PluginState.PENDING and self._present_on_disk(
                manifest, parent_stamps)
            entry: dict[str, Any] = {
                "name": name,
                "version": manifest.version,
                "description": getattr(manifest, "description", ""),
                "tier": getattr(manifest, "tier", "user"),
                "source": manifest.source.value,
                "state": state.value,
                "installed": rec is not None or present,
                "enabled": not (rec is not None and rec.get("enabled") is False),
            }
            contact = {
                "author": getattr(manifest, "author", ""),
                # Short human-friendly name for user-facing surfaces; blank
                # stays off the wire and the UI falls back to ``name``.
                "display_name": getattr(manifest, "display_name", ""),
                "email": getattr(manifest, "email", ""),
                "homepage": getattr(manifest, "homepage", ""),
                "repository": getattr(manifest, "repository", ""),
                "docs": getattr(manifest, "docs", ""),
                # The plugin's own glyph, so every surface that names this
                # plugin (cards, lists, the fault header) shows its icon
                # rather than a generic one.
                "icon": getattr(manifest, "icon", ""),
            }
            entry.update({k: v for k, v in contact.items() if v})
            # Internal plugins stay registered/active but must never be listed
            # by a user-facing surface (market, installed list, search).
            if getattr(manifest, "hidden", False):
                entry["hidden"] = True
            extra = {
                "license": getattr(manifest, "license", ""),
                "tags": list(getattr(manifest, "tags", None) or []),
                # Declared permission strings — the market detail view lists
                # them before install so the user sees the grant surface.
                "permissions": list(getattr(manifest, "permissions", None) or []),
                # The two other layers of the grant model travel with the
                # entry so a detail page can state what the plugin may
                # actually touch: `resources` is the fail-closed engine
                # vocabulary (file_read/file_write/network/process_spawn/…)
                # and `ui_permissions` the renderer surfaces it may reach.
                "resources": dict(getattr(manifest, "resources", None) or {}),
                "ui_permissions": dict(getattr(manifest, "ui_permissions", None) or {}),
                "activation": getattr(manifest, "activation", "deferred"),
                "transport": getattr(manifest, "transport", "local"),
                # Declarative capability listings — let consumers (plugin
                # market detail views, fault cards) show what the plugin
                # provides without probing its code.  Empty lists are
                # dropped so undeclared surfaces do not appear on the wire.
                "provides": {
                    key: values
                    for key, values in {
                        "tools": list(getattr(manifest, "provides_tools", None) or []),
                        "skills": list(getattr(manifest, "provides_skills", None) or []),
                        "hooks": list(getattr(manifest, "provides_hooks", None) or []),
                        "backends": list(getattr(manifest, "provides_backends", None) or []),
                        "context": list(getattr(manifest, "provides_context", None) or []),
                        "ui": list(getattr(manifest, "provides_ui", None) or []),
                        "gateways": list(getattr(manifest, "provides_gateways", None) or []),
                        "memory": list(getattr(manifest, "provides_memory", None) or []),
                        "mcp": list(getattr(manifest, "provides_mcp", None) or []),
                        "agents": list(getattr(manifest, "provides_agent", None) or []),
                    }.items()
                    if values
                },
            }
            entry.update({k: v for k, v in extra.items() if v})
            snapshot.append(entry)
        return snapshot

    def tool_owner(self, tool_name: str) -> str | None:
        """Name of the activated plugin that provides ``tool_name``.

        Served from a memoised ``tool -> owner`` map (rebuilt when the
        activation set changes via :meth:`_invalidate_cache`); the permission
        hot path used to re-scan every activated plugin on each lookup.
        Returns ``None`` for core tools and for names no active plugin claims.
        """
        if not tool_name:
            return None
        if self._owner_map is None:
            self._owner_map = self._build_owner_map()
        return self._owner_map.get(tool_name)

    def _build_owner_map(self) -> dict[str, str]:
        """Build ``tool_name -> owner`` across all activated plugins.

        Ownership is read from :meth:`_resolve_tools`, the exact list the
        agent injects, so the permission engine can never audit one plugin for
        a call the model routed to another.  Declared ``provides_tools`` then
        fills names no activated plugin live-provides (an activated shell whose
        code has not been imported yet); it never overrides a real provider.
        """
        owners: dict[str, str] = {}
        for _manifest, owner, tool in self._resolve_tools():
            owners[tool.name] = owner
        for name in self.list_activated():
            manifest = self._manifests.get(name)
            if manifest is None:
                continue
            for tool_name in manifest.provides_tools or ():
                owners.setdefault(str(tool_name), name)
        return owners

    def contact(self, name: str) -> dict[str, str]:
        """The plugin's declared support channels, empty strings omitted."""
        manifest = self._manifests.get(name)
        if manifest is None:
            return {}
        out = {
            "author": getattr(manifest, "author", ""),
            "email": getattr(manifest, "email", ""),
            "homepage": getattr(manifest, "homepage", ""),
            "repository": getattr(manifest, "repository", ""),
            "docs": getattr(manifest, "docs", ""),
        }
        return {k: v for k, v in out.items() if v}

    # ── Installed-plugin ledger (installed.json) ─────────────────

    @staticmethod
    def _installed_ledger_path() -> Path:
        """Path of the authoritative installed-plugin ledger."""
        from encre.paths import get_data_dir

        return get_data_dir("plugins", "installed.json", ensure=False)

    def _load_installed_ledger(self) -> dict[str, dict[str, Any]]:
        """Load ``{name: record}`` from ``installed.json`` (missing -> empty).

        Memoised per process against the file's ``st_mtime_ns``: the
        snapshot broadcast and the per-plugin disabled checks used to
        re-read the JSON on every call.  Returns a copy so callers that
        mutate the result (``record_installed`` / ``record_uninstalled``)
        never poison the memo.
        """
        path = self._installed_ledger_path()
        info = get_store().object_info(str(path))
        if info is None:
            self._ledger_mtime = None
            self._ledger_cache = {}
            return {}
        mtime = int(info.mtime * 1_000_000_000)
        if self._ledger_mtime == mtime:
            return dict(self._ledger_cache)
        try:
            raw = read_json(path, default=None)
            if not isinstance(raw, dict):
                raise ValueError("ledger is not a JSON object")
        except Exception:
            self._ledger_mtime = mtime
            self._ledger_cache = {}
            return {}
        plugins = raw.get("plugins") if isinstance(raw, dict) else None
        self._ledger_cache = plugins if isinstance(plugins, dict) else {}
        self._ledger_mtime = mtime
        return dict(self._ledger_cache)

    def _save_installed_ledger(self, records: dict[str, dict[str, Any]]) -> None:
        """Persist the installed-plugin ledger through the active store."""
        path = self._installed_ledger_path()
        write_json(path, {"version": 1, "plugins": records})
        # Drop the memo so the next read sees the freshly written content
        # even when the write lands within the same mtime tick.
        self._ledger_mtime = None

    def record_installed(
        self,
        name: str,
        version: str,
        *,
        source: str = "user",
        pkg_dir: str = "",
        sha256: str = "",
    ) -> None:
        """Add (or refresh) a plugin's entry in the installed ledger.

        An existing record's ``enabled`` flag is preserved so reinstalling
        a disabled plugin does not silently re-enable it.
        """
        records = self._load_installed_ledger()
        prev = records.get(name)
        records[name] = {
            "version": version,
            "source": source,
            "installed_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
            "enabled": True if prev is None else prev.get("enabled", True),
            "pkg_dir": pkg_dir,
            "sha256": sha256,
        }
        self._save_installed_ledger(records)

    def record_uninstalled(self, name: str) -> None:
        """Drop a plugin's entry from the installed ledger (no-op if absent).

        Its persistent state file is deleted too: an uninstalled plugin must
        not keep data on the user's machine.
        """
        records = self._load_installed_ledger()
        if name in records:
            records.pop(name)
            self._save_installed_ledger(records)
        try:
            from encre.plugins.state import state_path

            # Plugin state is a cross-process contract (workers read the same
            # path directly), so it stays a plain file, not a store document.
            state_path(name).unlink(missing_ok=True)
        except OSError as exc:
            logger.warning("Could not remove plugin state for '%s': %s", name, exc)

    def installed_records(self) -> dict[str, dict[str, Any]]:
        """Return the raw ``{name: record}`` installed ledger."""
        return self._load_installed_ledger()

    def is_plugin_disabled(self, name: str) -> bool:
        """True when the installed ledger marks *name* as disabled."""
        rec = self._load_installed_ledger().get(name)
        return rec is not None and rec.get("enabled") is False

    def set_plugin_enabled(self, name: str, enabled: bool) -> bool:
        """Persist the enabled flag and apply it to the live registry.

        Disabling deactivates the plugin immediately (side effects rolled
        back) and the flag survives restarts because activation paths skip
        disabled plugins.  Enabling re-activates through the registry's own
        host (same host as the ``plugin_confirm`` flow).  Returns ``False``
        only when *name* has nothing to switch — no manifest, or a manifest
        whose package is not on this machine.

        A plugin that is present but has no ledger record yet (the app's own
        ``system-default`` packages and entry-point installs never get one
        until the market installs them) is adopted into the ledger on the
        spot: the switch has to persist somewhere, and refusing used to make
        every one of those plugins answer "plugin 'x' is not installed" when
        the market's "Installed" tab offered an enable/disable toggle.
        """
        records = self._load_installed_ledger()
        rec = records.get(name)
        if rec is None:
            manifest = self._manifests.get(name)
            if manifest is None or not self._present_on_disk(manifest):
                return False
            self.record_installed(
                name,
                manifest.version,
                source=manifest.source.value,
                pkg_dir=str(getattr(manifest, "pkg_dir", "") or ""),
            )
            records = self._load_installed_ledger()
            rec = records.get(name)
            if rec is None:  # ledger write failed — nothing to persist into
                return False
        rec["enabled"] = bool(enabled)
        self._save_installed_ledger(records)
        if not enabled:
            if self._states.get(name) == PluginState.ACTIVATED:
                self.deactivate(name)
        elif self._states.get(name) != PluginState.PENDING:
            # Enabling re-activates through the registry's own host (same
            # host as the ``plugin_confirm`` flow).  PENDING plugins are
            # refused by activate() (dynamic authorisation) — leave them
            # awaiting confirm_activation instead of half-applying.
            self.activate(name, host=self.default_host_dict())
        # The ledger flag is part of the lifecycle snapshot; notify even when
        # the activation state did not change (e.g. disabling a dormant
        # plugin), so every surface sees the new enabled flag immediately.
        self._notify_plugins_changed()
        return True

    # ── Discovery ───────────────────────────────────────────────────


    # ── Lifecycle ────────────────────────────────────────────────────


    # ── Tool/Skill/Hook aggregation ───────────────────────────────


    def close_all_transports(self) -> None:
        """Close every active distributed plugin transport."""
        for name, transport in list(self._transports.items()):
            try:
                transport.deactivate()
                transport.close()
            except Exception:
                logger.warning("Failed to close transport '%s'", name, exc_info=True)
        self._transports.clear()

    def reset(self) -> None:
        """Deactivate everything and clear all registry state."""
        self.deactivate_all()
        self.close_all_transports()
        self._plugins.clear()
        self._manifests.clear()
        self._states.clear()
        self._failed.clear()
        self._undo_stack.clear()
        self._lazy.clear()
        self._lazy_registered.clear()
        self._pending.clear()
        self._transports.clear()
        self._invalidate_cache()


