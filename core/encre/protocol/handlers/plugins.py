#!/usr/bin/env python3
# -*- coding: utf-8 -*-

# Copyright © 2025-2026 Wenze Wei. All Rights Reserved.
#
# This file is part of Encre Agent.
# The Encre Agent project belongs to the Dunimd Team.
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

"""Plugin lifecycle handlers: install and uninstall.

Every install path lands under ``<data_dir>/plugins/``, the root the
``encre.plugins.ea_scan`` directory scanner reads, in one of two shapes: a
declarative package (``encre-plugin.json`` plus static files) or a
self-contained EA Python package (``pyproject.toml`` + importable module
exposing a ``create_plugin`` factory).  Three install routes feed them:

* manual configuration (sub-agent / MCP server) is converted by
  :mod:`encre.plugins.packaging` into a declarative package;
* a manifest-format zip (``encre-plugin.json`` plus static files) is rewritten
  as a declarative package by :func:`_convert_legacy_package`; a zip that also
  ships ``plugin.py`` must be built as a standard EA package with the
  ``encre-plugin`` CLI;
* a standard package ships as-is (a ``.whl`` wheel, unpacked by
  :func:`_install_wheel_package`, or a zip of an existing package, handled by
  :func:`_install_ea_package_zip`).

Standard packages are tier ``user``, so discovery registers them PENDING and
the install click itself confirms activation (the only point where plugin code
is imported) -- identical to the market-install flow.  After install the
lifecycle snapshot + UI sync are broadcast so every renderer updates
immediately.  Uninstalling removes the package directory from whichever root
contains it, drops it from the registry (deactivating first when needed) and
broadcasts again.

Code in an installed package is NOT imported during install -- discovery keeps
third-party plugins inert until the dynamic-authorisation flow approves them,
exactly like directory-scanned plugins.
"""

from __future__ import annotations

import asyncio
import base64
import hashlib
import io
import json
import logging
import shutil
import zipfile
from pathlib import Path
from typing import Any

from encre.server.protocol import (
    ClientGetPluginReadme,
    ClientMarketInstall,
    ClientPluginDisable,
    ClientPluginEnable,
    ClientPluginInstall,
    ClientPluginInstallAgent,
    ClientPluginInstallMCP,
    ClientPluginUninstall,
)

logger = logging.getLogger("encre.transport.ws")

# Size guards: an installed plugin package must stay well below these limits.
_MAX_ZIP_BYTES = 32 * 1024 * 1024
_MAX_UNPACKED_BYTES = 128 * 1024 * 1024


def _user_plugins_dir() -> Path:
    """Return the user-level plugin install root, creating it if absent.

    Returns:
        The ``<data_dir>/plugins`` directory, created on demand.
    """
    from encre import get_data_dir

    d = get_data_dir() / "plugins"
    d.mkdir(parents=True, exist_ok=True)
    return d


def _plugin_project_dirs() -> list[Path]:
    """Return every directory root a plugin package may live in.

    Returns:
        The user plugin root plus the project-local ``.encre/plugins`` root.
    """
    roots = [_user_plugins_dir()]
    project = (Path("./.encre/plugins/")).resolve()
    roots.append(project)
    return roots


def _find_plugin_dir(name: str, pkg_dir: str = "") -> Path | None:
    """Locate the installed directory of plugin *name*.

    Args:
        name: The plugin's manifest name.
        pkg_dir: The registry's discovered package directory, when known.

    Returns:
        The installed package directory, or ``None`` when not found.
    """
    if pkg_dir:
        candidate = Path(pkg_dir)
        if candidate.is_dir():
            return candidate
    for root in _plugin_project_dirs():
        if not root.is_dir():
            continue
        candidate = root / name
        if candidate.is_dir():
            return candidate
        # Central-repository installs unpack into ea-plugin-<name> (the scanner prefix; the manifest name is the bare <name>).
        candidate = root / f"ea-plugin-{name}"
        if candidate.is_dir():
            return candidate
        # The directory name may differ from the manifest name (e.g. a zip
        # "myplugin-1.0.0.zip" unpacks to "myplugin-1.0.0"); scan manifests to match.
        for entry in sorted(root.iterdir()):
            if not entry.is_dir() or entry.name.startswith("."):
                continue
            manifest = entry / "encre-plugin.json"
            if not manifest.is_file():
                continue
            try:
                import json

                data = json.loads(manifest.read_text(encoding="utf-8"))
                if data.get("name") == name:
                    return entry
            except Exception:
                continue
    return None


#: Largest README the About tab pulls in one frame -- the tab is a page of
#: prose, not a file browser, so anything bigger is reported rather than read.
_MAX_PLUGIN_README_BYTES = 256 * 1024


def _read_plugin_readme(pkg_dir: Path) -> str:
    """Read a plugin package's root README, case-insensitively.

    A package's About sheet is the ``README.md`` at its root; publishers spell
    the name in every casing (``README.md``, ``readme.markdown``), so the
    directory listing is scanned rather than one exact path probed.

    Args:
        pkg_dir: The plugin package's installed directory.

    Returns:
        The README text, ``""`` when the package ships none (the tab then
        shows a quiet "nothing here" note instead of an error).
    """
    try:
        if not pkg_dir.is_dir():
            return ""
        for entry in sorted(pkg_dir.iterdir()):
            if not entry.is_file():
                continue
            if entry.name.lower() not in ("readme.md", "readme.markdown"):
                continue
            if entry.stat().st_size > _MAX_PLUGIN_README_BYTES:
                return ""
            return entry.read_text("utf-8", errors="replace")
    except OSError:
        return ""
    return ""


def _read_wheel_module_readme(name: str) -> str:
    """Read the README shipped inside an installed wheel's module directory.

    Central-repository installs are wheels: the package lands under its
    importable module name (``site-packages/ea_skill_…``), invisible to the
    plugin-root scan.  The plugin's ``ea.plugins`` entry point names that
    module, so the metadata registry is walked and each matching module
    directory probed for a README; the first non-empty sheet wins.

    Args:
        name: The plugin's manifest name (the entry point's name).

    Returns:
        The README text, ``""`` when nothing importable ships one.
    """
    try:
        import importlib.util
        from importlib.metadata import entry_points

        for ep in entry_points(group="ea.plugins"):
            if ep.name != name:
                continue
            module = ep.value.split(".")[0]
            spec = importlib.util.find_spec(module)
            locations = getattr(spec, "submodule_search_locations", None) if spec else None
            if not locations:
                continue
            body = _read_plugin_readme(Path(next(iter(locations))))
            if body:
                return body
    except Exception:
        return ""
    return ""


def _read_catalog_readme(name: str) -> str:
    """Fall back to the central index's README copy for the plugin.

    The ea-cwh index pins each published plugin's README so the store front
    can introduce a plugin the machine has not installed yet.

    Args:
        name: The plugin's manifest name in the index.

    Returns:
        The indexed README text, ``""`` when the index is absent or silent.
    """
    try:
        from encre.market_catalog import catalog_entry

        entry = catalog_entry(name) or {}
        return str(entry.get("readme") or "")[:_MAX_PLUGIN_README_BYTES]
    except Exception:
        return ""


# -- Standard plugin package (EA Python package) conversion -------------

#: Directory and project prefixes the ``ea_scan`` scanner recognizes.
_EA_PKG_PREFIXES = ("ea-tool-", "ea-skill-", "ea-plugin-", "ea-connector-")


def _ea_names(safe: str) -> tuple[str, str]:
    """Normalize a package suffix into ``(project_name, module_name)``.

    The standard plugin package is an EA Python package: the directory /
    ``pyproject`` project name must carry an ``ea-`` prefix the scanner
    recognizes, and the importable module is the same name underscored
    (``ea_scan`` resolves modules only inside the ``ea_`` namespace).
    """
    proj = safe.strip().strip(".-")
    if not proj.startswith(_EA_PKG_PREFIXES):
        proj = f"ea-plugin-{proj}"
    return proj, proj.replace("-", "_")


def _unpack_zip_into(zf: zipfile.ZipFile, dest: Path, strip_top: bool) -> None:
    """Extract every regular file of *zf* into *dest* (zip-slip guarded).

    ``strip_top`` removes one common top-level folder (zips made from a
    directory) so package metadata lands directly inside *dest*.
    """
    names = [n.replace("\\", "/") for n in zf.namelist() if n.strip()]
    top: str | None = None
    if strip_top:
        tops = {n.split("/")[0] for n in names}
        if len(tops) == 1:
            top = next(iter(tops))
    for member in zf.infolist():
        if member.is_dir():
            continue
        rel = member.filename.replace("\\", "/")
        if top and rel.startswith(top + "/"):
            rel = rel[len(top) + 1:]
        if not rel or rel.endswith("/"):
            continue
        out = (dest / rel).resolve()
        if not str(out).startswith(str(dest.resolve())):
            raise ValueError("package contains an unsafe path")
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(zf.read(member))


def _toml_scalar(value: Any) -> str:
    """Escape *value* as a TOML basic string.

    JSON string literals are valid TOML basic strings, so ``json.dumps`` gives
    the escaping needed for a ``[project]`` value.

    Args:
        value: The value to render.

    Returns:
        The TOML-escaped string literal.
    """
    return json.dumps(str(value), ensure_ascii=False)


def _gen_wheel_pyproject(project: str, factory_target: str, version: str) -> str:
    """Render the ``pyproject.toml`` re-rendered beside an unpacked wheel.

    Wheels do not carry one, but the directory scanner reads identity and
    the factory mapping exclusively from ``pyproject.toml`` -- so the
    wheel's own single ``ea.plugins`` entry point is transcribed verbatim.

    Args:
        project: The sanitised project name.
        factory_target: The wheel's ``module:factory`` entry point target.
        version: Package version.

    Returns:
        The rendered ``pyproject.toml`` text.
    """
    module = factory_target.split(":", 1)[0].split(".", 1)[0]
    return "\n".join([
        "[build-system]",
        'requires = ["setuptools>=68", "wheel"]',
        'build-backend = "setuptools.build_meta"',
        "",
        "[project]",
        f"name = {_toml_scalar(project)}",
        f"version = {_toml_scalar(version)}",
        'description = ""',
        'requires-python = ">=3.11"',
        "",
        '[project.entry-points."ea.plugins"]',
        f"{module} = {_toml_scalar(factory_target)}",
        "",
        "[tool.ea]",
        'tier = "user"',
        'kind = "wheel"',
    ]) + "\n"


def _staging_dir(name: str) -> Path:
    """Return a fresh staging directory under the plugin root.

    Args:
        name: The staging label used as the directory name.

    Returns:
        The created staging directory path.
    """
    staging = _user_plugins_dir() / f".{name}.staging"
    if staging.exists():
        shutil.rmtree(str(staging), ignore_errors=True)
    staging.mkdir(parents=True)
    return staging


def _promote_staging(staging: Path, target: Path) -> Path:
    """Atomically move a finished staging tree onto *target* (replacing it).

    Args:
        staging: The staging directory holding the finished package.
        target: The final destination directory.

    Returns:
        The target path.
    """
    if target.exists():
        shutil.rmtree(str(target), ignore_errors=True)
    staging.rename(target)
    return target


def _install_wheel_package(zf: zipfile.ZipFile, filename: str) -> tuple[Path, str, str]:
    """Install a standard plugin wheel by unpacking it as an EA package.

    Mirrors the market installer's pip-free track: the wheel's
    ``entry_points.txt`` must carry exactly one ``ea.plugins`` entry in
    ``module:factory`` form, the payload is unpacked into a staging
    directory, a ``pyproject.toml`` is re-rendered beside the code (the
    scanner's metadata source), and the tree lands under
    ``<data>/plugins/<project>``.

    Args:
        zf: The opened wheel archive.
        filename: The original upload filename, used to derive the
            distribution name when the wheel's METADATA is absent.

    Returns:
        ``(package_dir, plugin_name, version)``.

    Raises:
        ValueError: not a plugin wheel, unsafe paths, or a name outside
            the reserved ``ea-`` namespaces.
    """
    import configparser

    ep_member = next(
        (n for n in zf.namelist() if n.endswith("entry_points.txt") and ".dist-info" in n), None)
    if ep_member is None:
        raise ValueError("wheel carries no entry_points.txt")
    cp = configparser.ConfigParser()
    cp.read_string(zf.read(ep_member).decode("utf-8"))
    if not cp.has_section("ea.plugins") or len(cp.options("ea.plugins")) != 1:
        raise ValueError("wheel is not a single standard Encre Agent plugin package")
    factory_target = cp.get("ea.plugins", cp.options("ea.plugins")[0]).strip()
    if ":" not in factory_target:
        raise ValueError("plugin entry point target is not 'module:factory'")

    dist_name = ""
    dist_version = ""
    meta_member = next(
        (n for n in zf.namelist() if n.endswith("METADATA") and ".dist-info" in n), None)
    if meta_member is not None:
        for line in zf.read(meta_member).decode("utf-8", "replace").splitlines():
            if line.startswith("Name:") and not dist_name:
                dist_name = line.split(":", 1)[1].strip()
            elif line.startswith("Version:") and not dist_version:
                dist_version = line.split(":", 1)[1].strip()
            if dist_name and dist_version:
                break
    if not dist_name:
        dist_name = Path(filename or "plugin").stem.split("-")[0]
    from encre.protocol.handlers.base import safe_pkg_name

    project, _module = _ea_names(safe_pkg_name(dist_name))
    if not project.startswith(_EA_PKG_PREFIXES):
        raise ValueError(f"'{dist_name}' is not a standard Encre Agent plugin package")

    staging = _staging_dir(project)
    try:
        for member in zf.infolist():
            if member.is_dir():
                continue
            out = (staging / member.filename.replace("\\", "/")).resolve()
            if not str(out).startswith(str(staging.resolve())):
                raise ValueError("wheel contains an unsafe path")
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_bytes(zf.read(member))
        (staging / "pyproject.toml").write_text(
            _gen_wheel_pyproject(project, factory_target, dist_version), encoding="utf-8")
        target = _promote_staging(staging, _user_plugins_dir() / project)
    finally:
        if staging.exists():
            shutil.rmtree(str(staging), ignore_errors=True)
    logger.info("[plugin_install] unpacked standard wheel '%s' into %s", project, target)
    return target, project, dist_version or "0.0.0"


def _install_ea_package_zip(zf: zipfile.ZipFile) -> tuple[Path, str, str]:
    """Install a zip that already IS a standard EA Python package.

    The archive must carry ``pyproject.toml`` (at its root, or inside one
    common top folder).  Identity comes from the parsed ``[project]``
    table; a name outside the reserved ``ea-`` namespaces is rejected
    because the directory scanner would never see the package.

    Args:
        zf: The opened zip archive.

    Returns:
        ``(package_dir, plugin_name, version)``.
    """
    import tomllib

    names = [n.replace("\\", "/") for n in zf.namelist() if n.strip()]
    strip_top = not any(n == "pyproject.toml" for n in names)
    staging = _staging_dir("ea-zip")
    try:
        _unpack_zip_into(zf, staging, strip_top)
        pyproject = staging / "pyproject.toml"
        if not pyproject.is_file():
            raise ValueError("package carries no pyproject.toml")
        data = tomllib.loads(pyproject.read_text(encoding="utf-8"))
        project_data = data.get("project") if isinstance(data.get("project"), dict) else {}
        raw_name = str((project_data or {}).get("name") or "").strip()
        if not raw_name or "/" in raw_name or "\\" in raw_name or ".." in raw_name:
            raise ValueError("package pyproject.toml carries no valid project name")
        if not raw_name.startswith(_EA_PKG_PREFIXES):
            raise ValueError(
                f"standard plugin package name must carry an ea- prefix (got '{raw_name}')")
        version = str((project_data or {}).get("version") or "0.0.0")
        eps = (project_data or {}).get("entry-points")
        eps = eps.get("ea.plugins") if isinstance(eps, dict) else None
        factory = next(iter(eps.values()), "") if isinstance(eps, dict) and eps else ""
        module = str(factory).split(":", 1)[0].split(".", 1)[0] if factory else raw_name.replace("-", "_")
        if not (staging / module).is_dir() and not (staging / f"{module}.py").is_file():
            raise ValueError(f"package module '{module}' not found in the archive")
        target = _promote_staging(staging, _user_plugins_dir() / raw_name)
    finally:
        if staging.exists():
            shutil.rmtree(str(staging), ignore_errors=True)
    logger.info("[plugin_install] installed standard package '%s' into %s", raw_name, target)
    return target, raw_name, version


def _convert_legacy_package(zf: zipfile.ZipFile) -> tuple[Path, str, str]:
    """Install a manifest-format zip as a declarative plugin package.

    A manifest-only package (``encre-plugin.json`` plus static files) is
    normalised and written through the unified pipeline
    (:meth:`PackageSpec.from_manifest` + ``write_package``) under the user
    plugin root.  A zip that also ships ``plugin.py`` carries executable code:
    it is rejected here and must be built as a standard EA package with the
    ``encre-plugin`` CLI.

    Args:
        zf: The opened zip archive.

    Returns:
        ``(package_dir, plugin_name, version)``.
    """
    from encre import PackageSpec, write_package

    names = [n.replace("\\", "/") for n in zf.namelist() if n.strip()]
    if any(n == "plugin.py" or n.endswith("/plugin.py") for n in names):
        raise ValueError(
            "package ships executable plugin.py code; build it as a standard "
            "EA package with the 'encre-plugin' CLI and upload that instead")
    strip_top = not any(n in ("encre-plugin.json", "plugin.py") for n in names)
    staging = _staging_dir("ea-convert")
    try:
        _unpack_zip_into(zf, staging, strip_top)
        manifest_path = staging / "encre-plugin.json"
        if not manifest_path.is_file():
            raise ValueError("package carries no encre-plugin.json")
        loaded = json.loads(manifest_path.read_text(encoding="utf-8-sig"))
        if not isinstance(loaded, dict):
            raise ValueError("encre-plugin.json must be a JSON object")
        spec = PackageSpec.from_manifest(loaded, staging)
        target = write_package(spec)
    finally:
        if staging.exists():
            shutil.rmtree(str(staging), ignore_errors=True)
    version = str(spec.manifest().get("version", ""))
    logger.info(
        "[plugin_install] installed declarative package '%s' into %s",
        spec.plugin_name, target)
    return target, spec.plugin_name, version


def _install_uploaded_package(data_b64: str, filename: str) -> tuple[Path, str, str, str]:
    """Decode, validate and unpack one uploaded plugin archive off-loop."""
    if not data_b64:
        raise ValueError("empty package payload")
    raw = base64.b64decode(data_b64, validate=False)
    if len(raw) > _MAX_ZIP_BYTES:
        raise ValueError("package exceeds the 32 MiB limit")
    if not zipfile.is_zipfile(io.BytesIO(raw)):
        raise ValueError("package is not a zip archive")

    with zipfile.ZipFile(io.BytesIO(raw)) as zf:
        names = [n.replace("\\", "/") for n in zf.namelist() if n.strip()]
        total = sum(zi.file_size for zi in zf.infolist())
        if total > _MAX_UNPACKED_BYTES:
            raise ValueError("unpacked size exceeds the 128 MiB limit")
        tops = {n.split("/")[0] for n in names}
        single_top = next(iter(tops)) if len(tops) == 1 else None
        is_wheel = filename.lower().endswith(".whl") or any(".dist-info/" in n for n in names)
        has_pyproject = any(n == "pyproject.toml" for n in names) or (
            single_top is not None and f"{single_top}/pyproject.toml" in names)
        has_legacy = any(
            n in ("encre-plugin.json", "plugin.py")
            or n.endswith("/encre-plugin.json") or n.endswith("/plugin.py")
            for n in names)
        if is_wheel:
            target, plugin_name, version = _install_wheel_package(zf, filename)
        elif has_pyproject:
            target, plugin_name, version = _install_ea_package_zip(zf)
        elif has_legacy:
            target, plugin_name, version = _convert_legacy_package(zf)
        else:
            preview = ", ".join(sorted(tops)[:5]) or "(empty)"
            raise ValueError(
                "package is neither a standard plugin package "
                "(pyproject.toml) nor a legacy package "
                f"(encre-plugin.json / plugin.py); top-level entries: {preview}")
        return target, plugin_name, version, hashlib.sha256(raw).hexdigest()


class PluginHandlers:
    """Plugin install/uninstall handlers.

    Mixed into :class:`encre.transport.ws.EncreWSHandler`; holds no state of
    its own and uses ``_manager``, ``_send`` and the plugin broadcast helpers
    from the composed handler.

    Lifecycle: stateless, constructed once per server.
    """

    async def _h_plugin_install(self, ws: Any, msg: ClientPluginInstall) -> None:
        """Install an uploaded archive as a plugin package.

        Three upload shapes are recognised and all land under
        ``<data_dir>/plugins/`` (the root the ``encre.plugins.ea_scan``
        directory scanner reads) as either a declarative package or a
        standard EA Python package:

        * a ``.whl`` wheel (or any zip carrying ``.dist-info``) whose
          ``entry_points.txt`` declares exactly one ``ea.plugins`` entry
          is unpacked as-is (:func:`_install_wheel_package`);
        * a zip that already IS a standard package (root
          ``pyproject.toml``) is validated and installed as-is
          (:func:`_install_ea_package_zip`);
        * a manifest-format ``encre-plugin.json`` package (static files only)
          is rewritten as a declarative package by
          :func:`_convert_legacy_package`; a package that also ships
          ``plugin.py`` is rejected and must be built with the
          ``encre-plugin`` CLI.

        After the package lands, the shared registry re-discovers it
        (tier ``user`` → PENDING), the install click records the ledger
        entry and confirms activation -- the only point where plugin code
        is imported -- and a lifecycle snapshot plus a UI sync are
        broadcast so every connected renderer updates without a
        reconnect.

        Args:
            ws: The originating connection, used for the success and error
                reply frames.
            msg: The client message carrying ``data_b64`` (zip payload) and
                an optional ``filename`` (disambiguates wheels).

        Returns:
            None.  Every outcome is reported to the client as a frame:
            ``plugin_installed`` on success, ``plugin_install_error`` on any
            failure.

        Raises:
            Nothing escapes.  Any validation or I/O error is converted into
            the error frame, so a malformed upload can never take down the
            handler.  A failed activation rolls the ledger entry back.
        """
        from encre import shared_plugin_registry_raw

        registry = shared_plugin_registry_raw()
        try:
            target, plugin_name, version, digest = await asyncio.to_thread(
                _install_uploaded_package, msg.data_b64, msg.filename or "")
            await registry.adiscover_all()
            # Record the authoritative installed.json ledger entry: version
            # tracking plus the persisted enabled flag (survives restarts).
            registry.record_installed(
                plugin_name, version,
                source="user", pkg_dir=str(target),
                sha256=digest,
            )
            # The install click IS the user approval: confirm the PENDING
            # package now (the only point its code is imported); a failed
            # activation rolls the ledger entry back, same as market flow.
            approved = registry.confirm_activation(
                plugin_name, host=registry.default_host_dict())
            if not approved:
                registry.record_uninstalled(plugin_name)
                reason = registry.list_failed().get(plugin_name, "activation failed")
                raise ValueError(f"plugin '{plugin_name}' failed to activate: {reason}")
            logger.info("[plugin_install] installed '%s' from upload", plugin_name)
            await self._resync_agent_plugins(mcp_changed=True)
            await self.broadcast_plugin_changed(registry.snapshot_states())
            await self.broadcast_plugin_ui_sync()
            await self._send(ws, "plugin_installed", name=plugin_name)
        except Exception as e:
            logger.error("[plugin_install] failed: %s", e)
            await self._send(ws, "plugin_install_error", message=str(e))

    async def _h_market_install(self, ws: Any, msg: ClientMarketInstall) -> None:
        """Install a catalogue plugin by name (market one-click install).

        Two sources, in order.  A plugin already discovered locally (it
        ships with the app or lives in a scanned plugin root) installs by
        writing its ``installed.json`` ledger entry and running it through
        the dynamic-authorisation activation path
        (:meth:`PluginRegistry.confirm_activation` imports pending code
        only now, re-verifies integrity, then activates).  A plugin known
        only to the central index (ea-cwh catalog) is first pip-installed
        pinned to the index version with sha256 artifact verification
        (:func:`encre.market_catalog.install_from_index`), then follows the
        exact same ledger + activation path -- clicking Install IS the user
        approval, and a failed activation rolls the ledger entry back.
        Replies ``market_installed`` / ``market_install_error``.

        Args:
            ws: The originating connection, used for the reply frames.
            msg: The client message carrying the plugin ``name`` and an
                optional ``version``.

        Returns:
            None.  Every outcome is reported to the client as a frame.
        """
        from encre import shared_plugin_registry_raw

        registry = shared_plugin_registry_raw()
        name = msg.name
        try:
            if not name:
                raise ValueError("missing plugin name")
            if registry.is_builtin(name):
                raise ValueError(
                    f"'{name}' is a built-in plugin: it cannot be replaced; "
                    "update the harness instead"
                )
            want_version = (msg.version or "").strip()
            if want_version:
                # An explicit release picked from the version history:
                # bypasses the update check and installs exactly that version
                # through the same digest-verified path.
                manifest = await self._install_from_central_index(registry, name, want_version)
                if manifest is None:
                    raise ValueError(f"plugin '{name}' has no version '{want_version}' in the catalogue")
            else:
                manifest = registry.get_manifest(name)
                if manifest is None:
                    await registry.adiscover_all()
                    manifest = registry.get_manifest(name)
                if manifest is not None:
                    # Installed-but-stale: when the index pins a newer version
                    # this click means UPDATE, so pull the pinned wheel instead
                    # of re-activating the copy sitting on disk.
                    from encre.market_catalog import has_update

                    if await asyncio.to_thread(has_update, name, str(manifest.version or "")):
                        manifest = (await self._install_from_central_index(registry, name)) or manifest
                if manifest is None:
                    manifest = await self._install_from_central_index(registry, name)
                if manifest is None:
                    raise ValueError(f"plugin '{name}' is not in the catalogue")
            registry.record_installed(
                name, str(manifest.version or "0.0.0"),
                source="market", pkg_dir=str(getattr(manifest, "pkg_dir", "") or ""),
            )
            if not registry.confirm_activation(name, host=registry.default_host_dict()):
                registry.record_uninstalled(name)
                reason = registry.list_failed().get(name, "activation failed")
                raise ValueError(f"plugin '{name}' failed to activate: {reason}")
            await self._resync_agent_plugins(mcp_changed=True)
            await self.broadcast_plugin_changed(registry.snapshot_states())
            await self.broadcast_plugin_ui_sync()
            await self._send(ws, "market_installed", name=name)
        except Exception as e:
            logger.error("[market_install] failed: %s", e)
            await self._send(ws, "market_install_error", name=name, message=str(e))

    async def _install_from_central_index(self, registry: Any, name: str, version: str = "") -> Any:
        """Install a central-repository plugin and return its manifest.

        Args:
            registry: The shared plugin registry (re-discovered after the
                pip install so the new entry point is picked up).
            name: Catalog plugin name from the market frame.
            version: Optional exact release to install from the entry's
                version history; empty installs the newest pinned one.  An
                unknown version returns ``None`` (the caller raises).

        Returns:
            The discovered ``PluginManifest``, or ``None`` when the index
            knows nothing under this name (the caller raises).

        Raises:
            Exception: pip/download/hash failures propagate verbatim into
                the ``market_install_error`` reply.
        """
        from encre.market_catalog import catalog_entry, install_from_index

        entry = await asyncio.to_thread(catalog_entry, name)
        if entry is None:
            return None
        version = (version or "").strip()
        if version:
            rel = next(
                (r for r in entry.get("releases") or []
                 if isinstance(r, dict) and str(r.get("version")) == version),
                None,
            )
            if rel is None:
                return None
            entry = {**entry, "version": version, "artifacts": rel.get("artifacts") or {}}
        await asyncio.to_thread(install_from_index, entry)
        await registry.adiscover_all()
        return registry.get_manifest(name)

    async def _h_plugin_uninstall(self, ws: Any, msg: ClientPluginUninstall) -> None:
        """Uninstall a plugin by name, removing both its registry entry and files.

        Deregisters the plugin from the shared registry -- which deactivates it
        first if it is live -- then deletes whichever plugin directory
        :func:`_find_plugin_dir` resolves, and broadcasts the resulting
        lifecycle snapshot and UI sync.

        Args:
            ws: The originating connection, used for the success and error
                reply frames.
            msg: The client message carrying the plugin ``name``.

        Returns:
            None.  Reports ``plugin_uninstalled`` on success or
            ``plugin_uninstall_error`` on failure.

        Raises:
            Nothing escapes; every failure is converted into the error frame.

        Note:
            Registry removal precedes directory deletion deliberately: removing
            the directory first would leave any loaded plugin code holding a
            reference into files that are about to disappear.  If the name is
            neither registered nor installed anywhere, an error is raised rather
            than silently succeeding.
        """

        from encre import shared_plugin_registry_raw

        registry = shared_plugin_registry_raw()
        name = msg.name
        try:
            if not name:
                raise ValueError("missing plugin name")
            if registry.is_builtin(name):
                raise ValueError(
                    f"plugin '{name}' is built in: it cannot be uninstalled; "
                    "use plugin_reload to update it"
                )
            # Drop from the registry first (deactivating when needed) so no
            # live code references the directory being removed.
            manifest = registry.get_manifest(name)
            removed_registry = registry.unregister(name)
            registry.record_uninstalled(name)
            plugin_dir = _find_plugin_dir(
                name, str(getattr(manifest, "pkg_dir", "") or ""))
            if plugin_dir is not None:
                await asyncio.to_thread(shutil.rmtree, str(plugin_dir), ignore_errors=True)
                logger.info("[plugin_uninstall] removed directory %s", plugin_dir)
            elif not removed_registry:
                raise ValueError(f"plugin '{name}' is not installed")
            await self.broadcast_plugin_changed(registry.snapshot_states())
            await self.broadcast_plugin_ui_sync()
            await self._send(ws, "plugin_uninstalled", name=name)
        except Exception as e:
            logger.error("[plugin_uninstall] failed: %s", e)
            await self._send(ws, "plugin_uninstall_error", name=name, message=str(e))

    async def _h_get_plugin_readme(self, ws: Any, msg: ClientGetPluginReadme) -> None:
        """Reply with a plugin package's own README text.

        Three sources are tried in order -- the installed plugin directory,
        an installed wheel's module directory, and the central index's
        pinned copy -- so a plugin introduces itself whether it is unpacked,
        wheel-installed, or merely browsable in the store front.  A plugin
        with none of the three answers with an empty body -- the About tab
        renders a quiet note, not an error.

        Args:
            ws: The connection to answer.
            msg: The client message carrying the plugin ``name``.

        Returns:
            None.  Sends ``plugin_readme`` with the README body.
        """
        name = (msg.name or "").strip()
        try:
            if not name:
                raise ValueError("missing plugin name")
            from encre import shared_plugin_registry_raw

            manifest = shared_plugin_registry_raw().get_manifest(name)
            pkg_dir = await asyncio.to_thread(
                _find_plugin_dir, name, str(getattr(manifest, "pkg_dir", "") or ""))
            body = await asyncio.to_thread(_read_plugin_readme, pkg_dir) if pkg_dir else ""
            if not body:
                body = await asyncio.to_thread(_read_wheel_module_readme, name)
            if not body:
                body = await asyncio.to_thread(_read_catalog_readme, name)
            await self._send(ws, "plugin_readme", name=name, body=body)
        except Exception as e:
            logger.error(f"[get_plugin_readme] failed: {e}")
            await self._send(ws, "plugin_readme", name=name, body="", error=str(e))

    # -- Enable / disable (persisted in installed.json) ---------------------

    async def _resync_agent_plugins(self, mcp_changed: bool = False) -> None:
        """Push the current plugin activation set into the live agent.

        Re-runs the agent's plugin loader so tool/skill/MCP/sub-agent
        injections reconcile against the registry; reconnects MCP when the
        plugin-provided server set may have changed.  Best-effort: a
        session-less server must not break the lifecycle broadcast.

        Args:
            mcp_changed: Whether the plugin change may have altered the set of
                MCP servers, requiring a reconnect.
        """
        try:
            info = self._get_or_create_session()
            self._manager.touch(info.session_id)
            info.agent.reload_plugins()
            if mcp_changed:
                await info.agent.reconnect_mcp()
        except Exception as e:
            logger.warning("[plugin_handlers] agent resync failed: %s", e)

    async def _h_plugin_enable(self, ws: Any, msg: ClientPluginEnable) -> None:
        """Enable a disabled installed plugin and re-activate it live.

        The enabled flag is persisted in the ``installed.json`` ledger, so
        the choice survives restarts: activation paths skip disabled
        plugins.  Replies ``plugin_enabled`` or ``plugin_enable_error``.

        Args:
            ws: The originating connection, used for the reply frames.
            msg: The client message carrying the plugin ``name``.

        Returns:
            None.  Every outcome is reported to the client as a frame.
        """
        from encre import shared_plugin_registry_raw

        registry = shared_plugin_registry_raw()
        name = msg.name
        try:
            if not name:
                raise ValueError("missing plugin name")
            if not registry.set_plugin_enabled(name, True):
                raise ValueError(f"plugin '{name}' is not installed")
            await self._resync_agent_plugins(mcp_changed=True)
            await self.broadcast_plugin_changed(registry.snapshot_states())
            await self.broadcast_plugin_ui_sync()
            await self._send(ws, "plugin_enabled", name=name)
        except Exception as e:
            logger.error("[plugin_enable] failed: %s", e)
            await self._send(ws, "plugin_enable_error", name=name, message=str(e))

    async def _h_plugin_disable(self, ws: Any, msg: ClientPluginDisable) -> None:
        """Disable an installed plugin (deactivates it; persisted across restarts).

        Replies ``plugin_disabled`` or ``plugin_disable_error``.

        Args:
            ws: The originating connection, used for the reply frames.
            msg: The client message carrying the plugin ``name``.

        Returns:
            None.  Every outcome is reported to the client as a frame.
        """
        from encre import shared_plugin_registry_raw

        registry = shared_plugin_registry_raw()
        name = msg.name
        try:
            if not name:
                raise ValueError("missing plugin name")
            if not registry.set_plugin_enabled(name, False):
                raise ValueError(f"plugin '{name}' is not installed")
            await self._resync_agent_plugins(mcp_changed=True)
            await self.broadcast_plugin_changed(registry.snapshot_states())
            await self.broadcast_plugin_ui_sync()
            await self._send(ws, "plugin_disabled", name=name)
        except Exception as e:
            logger.error("[plugin_disable] failed: %s", e)
            await self._send(ws, "plugin_disable_error", name=name, message=str(e))

    # -- Unified install pipeline: spec plugins (MCP / agent) ---------------

    async def _h_plugin_install_mcp(self, ws: Any, msg: ClientPluginInstallMCP) -> None:
        """Install an MCP server *as a plugin* through the unified pipeline.

        The manual route: the server configuration is converted by
        :func:`encre.plugins.packaging.mcp_spec` into a declarative plugin
        package whose manifest records ``contributes.mcp_servers`` so the
        loader injects it into ``config.mcp_servers`` (and drops it again when
        the plugin is disabled or uninstalled).  ``install_package`` performs
        write → discover → ledger → activation.  Replies
        ``plugin_installed_mcp`` or ``plugin_install_mcp_error``.

        Args:
            ws: The originating connection, used for the reply frames.
            msg: The client message carrying the server ``name`` and config.

        Returns:
            None.  Every outcome is reported to the client as a frame.
        """
        from encre import install_package, mcp_spec, shared_plugin_registry_raw

        registry = shared_plugin_registry_raw()
        try:
            name = (msg.name or "").strip()
            if not name:
                raise ValueError("missing MCP server name")
            if not isinstance(msg.server, dict) or not msg.server:
                raise ValueError("missing MCP server config")
            spec = mcp_spec(name, msg.server, source="user")
            result = install_package(registry, spec)
            if not result.ok:
                raise ValueError(result.reason or f"plugin '{spec.plugin_name}' install failed")
            await self._resync_agent_plugins(mcp_changed=True)
            await self.broadcast_plugin_changed(registry.snapshot_states())
            await self.broadcast_plugin_ui_sync()
            await self._send(ws, "plugin_installed_mcp", name=name)
        except Exception as e:
            logger.error("[plugin_install_mcp] failed: %s", e)
            await self._send(ws, "plugin_install_mcp_error", name=msg.name, message=str(e))

    async def _h_plugin_install_agent(self, ws: Any, msg: ClientPluginInstallAgent) -> None:
        """Install a sub-agent *as a plugin* through the unified pipeline.

        The manual route: the sub-agent definition is converted by
        :func:`encre.plugins.packaging.agent_spec` into a declarative plugin
        package whose manifest records ``contributes.agents`` so the loader
        appends it to ``config.sub_agents``, alongside the main agent and
        never altering its identity.  ``install_package`` performs
        write → discover → ledger → activation.  Replies
        ``plugin_installed_agent`` or ``plugin_install_agent_error``.

        Args:
            ws: The originating connection, used for the reply frames.
            msg: The client message carrying the ``agent`` definition.

        Returns:
            None.  Every outcome is reported to the client as a frame.
        """
        from encre import agent_spec, install_package, shared_plugin_registry_raw

        registry = shared_plugin_registry_raw()
        try:
            agent = msg.agent if isinstance(msg.agent, dict) else {}
            name = str(agent.get("name", "")).strip()
            if not name:
                raise ValueError("sub-agent definition requires a 'name'")
            spec = agent_spec(agent, source="user")
            result = install_package(registry, spec)
            if not result.ok:
                raise ValueError(result.reason or f"plugin '{spec.plugin_name}' install failed")
            await self._resync_agent_plugins(mcp_changed=False)
            await self.broadcast_plugin_changed(registry.snapshot_states())
            await self.broadcast_plugin_ui_sync()
            await self._send(ws, "plugin_installed_agent", name=name)
        except Exception as e:
            logger.error("[plugin_install_agent] failed: %s", e)
            await self._send(ws, "plugin_install_agent_error", name="", message=str(e))
