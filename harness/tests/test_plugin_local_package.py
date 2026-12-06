"""A scaffolded package copied into the user plugin directory must load.

This covers the no-shell install path documented by the plugin-development
skill: ``plugin_api(template)`` -> write files -> copy the package under
``<data_root>/plugins`` -> ``manage(plugin_restart)``.  Discovery previously
only looked for ``plugin.py`` at the package root, so a standard
``pyproject.toml`` + ``<module>/plugin.py`` layout was ignored.
"""

from __future__ import annotations

from pathlib import Path

from encre.pluginapi import template
from encre.plugins.registry import PluginRegistry
from encre.plugins.types import PluginSource


def _materialize(tmp_path: Path, kind: str) -> tuple[str, Path]:
    package = template("localdemo", kind)
    root = tmp_path / package["dist"]
    for relative, content in package["files"].items():
        target = root / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(str(content), encoding="utf-8")
    return str(package["dist"]), root


def test_packaged_full_plugin_loads_from_directory(tmp_path: Path) -> None:
    name, root = _materialize(tmp_path, "full")
    registry = PluginRegistry()
    registry._load_packaged_plugin(root, PluginSource.USER)
    assert name in registry._plugins
    plugin = registry._plugins[name]
    assert plugin.manifest.pkg_dir == str(root)
    assert plugin.manifest.source is PluginSource.USER


def test_directory_scan_finds_packaged_plugin(tmp_path: Path) -> None:
    name, _root = _materialize(tmp_path, "full")
    registry = PluginRegistry()
    registry._discover_directory(str(tmp_path), PluginSource.USER)
    assert name in registry._plugins


def test_packaged_tool_plugin_loads_from_directory(tmp_path: Path) -> None:
    name, root = _materialize(tmp_path, "tool")
    registry = PluginRegistry()
    registry._load_packaged_plugin(root, PluginSource.USER)
    assert name in registry._plugins
    assert registry._plugins[name].get_tools()
