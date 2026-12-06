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

"""Unified install pipeline: convert anything into a standard plugin package.

MCP servers, skills and sub-agents -- whatever their origin (the model's
``manage`` tool, the desktop settings UI, a dropped SKILL.md / zip) -- are
never installed directly.  They are first converted into a standard
declarative plugin package (a directory holding a complete
``encre-plugin.json`` plus its static files), and that package then goes
through the one install path every plugin uses:

    convert -> write package -> discover -> ledger -> confirm_activation

``confirm_activation`` is where the registry applies its gates (manifest
validation, dependency contract, integrity re-check, out-of-process
transport for the ``user`` tier).  Nothing in this module executes plugin
code: a declarative package carries data only.

Executable tools are deliberately NOT accepted here.  Model- or user-authored
code must ship as a real EA package built with the ``encre-plugin`` CLI so it
is scanned, versioned and run out of process like any third-party plugin.
"""

from __future__ import annotations

import json
import re
import shutil
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from encre.contracts.version import HARNESS_VERSION
from encre.logging_config import get_logger
from encre.plugins.manifest import MANIFEST_FILENAME, is_valid_plugin_name

logger = get_logger("encre.plugins.packaging")

#: Contribution kinds a declarative package may carry, mapped to the
#: ``contributes`` key the manifest loader reads.
KIND_CONTRIBUTES_KEY: dict[str, str] = {
    "skill": "skills",
    "mcp": "mcp_servers",
    "agent": "agents",
}

_SAFE_RE = re.compile(r"[^\w.-]+", re.UNICODE)

#: Signed-package sidecar; a source tree being copied never carries it over.
_SIG_FILENAME = "encre-plugin.sig"


def package_name(kind: str, name: str) -> str:
    """Return the canonical plugin identity for a converted contribution.

    One naming rule for every install surface: ``<kind>-<sanitised name>``.
    The name is lowercased; everything outside ``\\w``, ``.`` and ``-``
    collapses to ``-`` (``\\w`` is Unicode-aware, so CJK names survive
    intact).  The result is trimmed to 64 characters and falls back to
    ``item`` when nothing usable remains.  Raises ``ValueError`` when *kind*
    is unknown or the result is not a valid plugin name.
    """
    if kind not in KIND_CONTRIBUTES_KEY:
        raise ValueError(f"unsupported package kind '{kind}'")
    safe = _SAFE_RE.sub("-", str(name).strip()).lower().strip(".-")[:64].strip(".-")
    if not safe:
        safe = "item"
    ident = f"{kind}-{safe}"
    if not is_valid_plugin_name(ident):
        raise ValueError(f"invalid plugin name '{ident}'")
    return ident


@dataclass
class PackageSpec:
    """A contribution converted into a declarative plugin package."""

    kind: str
    name: str
    description: str
    entries: list[dict[str, Any]]
    #: Extra static files written beside the manifest (relative path -> text).
    files: dict[str, str] = field(default_factory=dict)
    #: Directory tree copied into the package before ``files`` are written.
    source_dir: Path | None = None
    #: Fixed plugin identity, set when an existing manifest's name must be
    #: preserved verbatim; empty means derive it from ``kind`` and ``name``.
    ident: str = ""
    #: Preserved manifest for a package converted from an existing one.
    base_manifest: dict[str, Any] | None = None
    display_name: str = ""
    author: str = "user"
    source: str = "user"

    @property
    def plugin_name(self) -> str:
        if self.ident:
            return self.ident
        return package_name(self.kind, self.name)

    def manifest(self) -> dict[str, Any]:
        """Render a complete ``encre-plugin.json`` (every required field)."""
        if self.base_manifest is not None:
            return dict(self.base_manifest)
        key = KIND_CONTRIBUTES_KEY[self.kind]
        data: dict[str, Any] = {
            "name": self.plugin_name,
            "version": HARNESS_VERSION,
            "description": self.description or f"{self.kind} plugin: {self.name}",
            "icon": "",
            "author": self.author,
            "license": "",
            "tags": [self.kind, f"source:{self.source}"],
            "tier": "user",
            "engines": {"encre": f">={HARNESS_VERSION}"},
            "activation": "core",
            "permissions": [],
            "contributes": {key: [dict(e) for e in self.entries]},
        }
        if self.display_name:
            data["display_name"] = self.display_name
        return data

    @classmethod
    def from_manifest(
        cls, manifest: dict[str, Any], source_dir: Path, *, source: str = "user"
    ) -> PackageSpec:
        """Build a spec around an existing (possibly incomplete) manifest.

        The manifest is normalised: ``name`` must be present and valid,
        ``contributes`` is preserved verbatim, and every required field the
        loader gates on (``description``, ``icon``, ``author``, ``license``,
        ``tags``, ``tier``, ``engines``, ``activation``, ``permissions``) gets
        the same neutral default :meth:`manifest` uses when missing.  The
        package identity is the manifest name, not a ``<kind>-`` derivation.
        """
        name = str(manifest.get("name", "")).strip()
        if not name:
            raise ValueError("manifest requires a 'name'")
        if not is_valid_plugin_name(name):
            raise ValueError(f"invalid plugin name '{name}'")
        data = dict(manifest)
        contributes = data.get("contributes")
        contributes = dict(contributes) if isinstance(contributes, dict) else {}
        data["contributes"] = contributes
        data["name"] = name
        data["version"] = str(data.get("version", "") or HARNESS_VERSION)
        data["description"] = str(data.get("description", ""))
        data["icon"] = str(data.get("icon", ""))
        data["author"] = str(data.get("author", "")) or "user"
        data["license"] = str(data.get("license", ""))
        data["tags"] = list(data.get("tags")) if isinstance(data.get("tags"), list) else []
        data["tier"] = str(data.get("tier", "")) or "user"
        engines = data.get("engines")
        data["engines"] = (
            dict(engines) if isinstance(engines, dict) and engines
            else {"encre": f">={HARNESS_VERSION}"}
        )
        data["activation"] = str(data.get("activation", "")) or "core"
        data["permissions"] = (
            list(data.get("permissions")) if isinstance(data.get("permissions"), list) else []
        )
        kind = "skill"
        for key, value in (("mcp_servers", "mcp"), ("agents", "agent"), ("skills", "skill")):
            if contributes.get(key):
                kind = value
                break
        return cls(
            kind=kind,
            name=name,
            description=data["description"],
            entries=[],
            source_dir=source_dir,
            ident=name,
            base_manifest=data,
            display_name=str(data.get("display_name", "")),
            author=data["author"],
            source=source,
        )


def skill_spec(name: str, description: str, body: str, *, source: str = "user") -> PackageSpec:
    """Convert a skill (SKILL.md text) into a package spec."""
    if not body.strip():
        raise ValueError("skill body is empty")
    text = body if body.lstrip().startswith("#") else f"# {name}\n\n{description}\n\n{body}"
    return PackageSpec(
        kind="skill",
        name=name,
        description=description,
        entries=[{"name": name, "path": "SKILL.md"}],
        files={"SKILL.md": text},
        source=source,
    )


def mcp_spec(name: str, server: dict[str, Any], *, source: str = "user") -> PackageSpec:
    """Convert an MCP server config (``command``/``args`` or ``url``) into a package spec."""
    entry = {k: v for k, v in dict(server).items() if k != "name"}
    if not entry.get("command") and not entry.get("url"):
        raise ValueError("an MCP server needs 'command' (stdio) or 'url' (HTTP)")
    if entry.get("command") and entry.get("url"):
        raise ValueError("specify either 'command' or 'url', not both")
    entry.setdefault("type", "stdio" if entry.get("command") else "http")
    return PackageSpec(
        kind="mcp",
        name=name,
        description=f"MCP server plugin: {name}",
        entries=[{"name": name, **entry}],
        source=source,
    )


def agent_spec(definition: dict[str, Any], *, source: str = "user") -> PackageSpec:
    """Convert a sub-agent definition into a package spec."""
    name = str(definition.get("name", "")).strip()
    if not name:
        raise ValueError("a sub-agent definition requires a 'name'")
    return PackageSpec(
        kind="agent",
        name=name,
        description=str(definition.get("description", "")) or f"Agent plugin: {name}",
        entries=[dict(definition)],
        source=source,
    )


def plugins_root() -> Path:
    """The single plugin install root (shared with discovery)."""
    from encre.plugins.ea_scan import _plugin_install_root

    root = _plugin_install_root()
    root.mkdir(parents=True, exist_ok=True)
    return root


def _copy_source_tree(source_dir: Path, target: Path, resolved_base: Path) -> None:
    """Copy *source_dir* into *target*, skipping manifests and caches.

    Only regular files are copied; ``__pycache__`` directories, the manifest
    written by this pipeline and the signature sidecar are skipped so the
    freshly rendered ``encre-plugin.json`` is authoritative.  Every
    destination path is confined to *target* (which itself sits inside the
    plugin root), so a symlinked or crafted tree cannot escape it.
    """
    src_root = source_dir.resolve()
    if not src_root.is_dir():
        raise ValueError(f"source directory does not exist: {source_dir}")
    target_root = target.resolve()
    for path in sorted(src_root.rglob("*")):
        rel = path.relative_to(src_root)
        if "__pycache__" in rel.parts:
            continue
        if path.name in (MANIFEST_FILENAME, _SIG_FILENAME):
            continue
        if not path.is_file():
            continue
        dest = (target / rel).resolve()
        if resolved_base not in dest.parents or target_root not in dest.parents:
            raise ValueError(f"file path escapes the package: {rel}")
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, dest)


def write_package(spec: PackageSpec, root: Path | None = None) -> Path:
    """Materialise *spec* as a package directory; returns the directory.

    An existing package with the same identity is replaced.  When
    ``spec.source_dir`` is set its tree is copied first, then ``spec.files``
    is written over it, then the manifest.  Every path is confined to the
    package directory.
    """
    base = root or plugins_root()
    target = base / spec.plugin_name
    resolved_base = base.resolve()
    if target.resolve().parent != resolved_base:
        raise ValueError(f"package path escapes the plugin root: {target}")
    if target.exists():
        shutil.rmtree(target)
    target.mkdir(parents=True)
    if spec.source_dir is not None:
        _copy_source_tree(spec.source_dir, target, resolved_base)
    for rel, text in spec.files.items():
        dest = (target / rel).resolve()
        if resolved_base not in dest.parents or target.resolve() not in dest.parents:
            raise ValueError(f"file path escapes the package: {rel}")
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(text, encoding="utf-8")
    (target / MANIFEST_FILENAME).write_text(
        json.dumps(spec.manifest(), indent=2, ensure_ascii=False), encoding="utf-8"
    )
    return target


@dataclass
class InstallResult:
    ok: bool
    plugin_name: str
    pkg_dir: str = ""
    reason: str = ""


def install_package(registry: Any, spec: PackageSpec, *, root: Path | None = None) -> InstallResult:
    """Write *spec* and run it through the registry's single install path.

    On any failure the ledger entry and the written directory are removed,
    so a rejected install leaves nothing behind.
    """
    plugin_name = spec.plugin_name
    try:
        pkg_dir = write_package(spec, root)
    except Exception as exc:
        return InstallResult(False, plugin_name, reason=f"package write failed: {exc}")
    try:
        registry.discover_all()
        if registry.get_manifest(plugin_name) is None:
            raise RuntimeError("package was not discovered (manifest rejected)")
        registry.record_installed(
            plugin_name, HARNESS_VERSION, source=spec.source, pkg_dir=str(pkg_dir)
        )
        if not registry.confirm_activation(plugin_name, host=registry.default_host_dict()):
            reason = registry.list_failed().get(plugin_name, "activation failed")
            raise RuntimeError(reason)
    except Exception as exc:
        logger.warning("install of '%s' rejected: %s", plugin_name, exc)
        try:
            registry.record_uninstalled(plugin_name)
            registry.unregister(plugin_name)
        except Exception:
            logger.debug("cleanup of '%s' failed", plugin_name, exc_info=True)
        shutil.rmtree(pkg_dir, ignore_errors=True)
        return InstallResult(False, plugin_name, reason=str(exc))
    return InstallResult(True, plugin_name, pkg_dir=str(pkg_dir))


def uninstall_package(registry: Any, plugin_name: str, *, root: Path | None = None) -> bool:
    """Remove a plugin's ledger record, runtime registration and package directory.

    The inverse of :func:`install_package` for rollback and manual removal:
    the installed-ledger entry is dropped first, the plugin is unregistered
    (which deactivates it), and finally the package directory on disk is
    deleted.  The directory comes from the ledger's ``pkg_dir`` when present,
    otherwise from ``(root or plugins_root()) / plugin_name``; it is only
    removed after verifying it resolves strictly inside the plugin root, so a
    tampered ledger cannot escape the install tree.  Every cleanup failure is
    logged and swallowed -- the return value reports whether the runtime
    registration was actually removed.
    """
    from encre.plugins.registry import manifest_is_builtin

    try:
        if manifest_is_builtin(registry.get_manifest(plugin_name)):
            logger.warning("refusing to uninstall built-in plugin '%s'", plugin_name)
            return False
    except Exception:
        logger.debug("built-in check failed for '%s'", plugin_name, exc_info=True)
    record: dict[str, Any] = {}
    try:
        record = registry.installed_records().get(plugin_name) or {}
    except Exception:
        logger.warning("could not read the installed ledger for '%s'", plugin_name, exc_info=True)
    try:
        registry.record_uninstalled(plugin_name)
    except Exception:
        logger.warning("could not drop the ledger entry for '%s'", plugin_name, exc_info=True)
    removed = False
    try:
        removed = bool(registry.unregister(plugin_name))
    except Exception:
        logger.warning("could not unregister plugin '%s'", plugin_name, exc_info=True)
    try:
        base = (root or plugins_root()).resolve()
        pkg_dir = str(record.get("pkg_dir", "") or "").strip()
        target = (Path(pkg_dir) if pkg_dir else base / plugin_name).resolve()
        if target != base and target.is_relative_to(base):
            if target.is_dir():
                shutil.rmtree(target)
        else:
            logger.warning(
                "package path for '%s' escapes the plugin root; not deleting", plugin_name
            )
    except Exception:
        logger.warning(
            "could not remove the package directory for '%s'", plugin_name, exc_info=True
        )
    return removed


__all__ = [
    "KIND_CONTRIBUTES_KEY",
    "InstallResult",
    "PackageSpec",
    "agent_spec",
    "install_package",
    "mcp_spec",
    "package_name",
    "plugins_root",
    "skill_spec",
    "uninstall_package",
    "write_package",
]
