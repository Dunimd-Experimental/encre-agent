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

"""Harness-level seam over the Rust kernel.

The compiled extension (``encre._native``) and its thin re-export module
(``encre.native``) are base internals.  Product code and third-party plugins
must never import either one directly: the kernel ABI may change between
releases, while this module is part of the stable public surface.

Each wrapper states the contract the product may rely on.  A capability that
the product needs but is missing here is a base gap to fill in this module,
never a reason to reach for the extension.
"""

from __future__ import annotations

from encre.native import (
    ea_build_secret as _ea_build_secret,
    hkdf_sha256_expand as _hkdf_sha256_expand,
    hkdf_sha256_extract as _hkdf_sha256_extract,
    permission_check_plugin_ui as _permission_check_plugin_ui,
)

__all__ = [
    "build_secret",
    "hkdf_sha256_expand",
    "hkdf_sha256_extract",
    "plugin_ui_allowed",
]


def plugin_ui_allowed(plugin_id: str, surface: str, detail: str = "") -> bool:
    """Return whether ``plugin_id`` may expose ``surface`` to the UI.

    This is the fail-closed plugin UI gate: an unknown plugin, an unknown
    surface, or an unavailable kernel all yield ``False``.

    Args:
        plugin_id: Installed plugin identifier (its package/source name).
        surface: UI surface being requested, for example ``"providers"`` or
            ``"tool_meta"``.
        detail: Optional extra discriminator forwarded to the kernel (for
            example a specific provider id).

    Returns:
        ``True`` only when the kernel grants the surface.
    """
    try:
        return bool(_permission_check_plugin_ui(plugin_id, surface, detail))
    except Exception:
        return False


def hkdf_sha256_extract(salt: bytes, ikm: bytes) -> bytes:
    """RFC 5869 Extract step: ``PRK = HMAC-SHA256(salt, IKM)``.

    Args:
        salt: Non-secret salt; may be empty.
        ikm: Input keying material.

    Returns:
        The 32-byte pseudorandom key.
    """
    return bytes(_hkdf_sha256_extract(salt, ikm))


def hkdf_sha256_expand(prk: bytes, info: bytes, length: int = 32) -> bytes:
    """RFC 5869 Expand step: derive ``length`` output bytes from ``prk``.

    Args:
        prk: Pseudorandom key produced by :func:`hkdf_sha256_extract`.
        info: Context/application-specific info string.
        length: Number of output bytes; must be positive.

    Returns:
        Exactly ``length`` bytes.

    Raises:
        ValueError: If ``length`` is not positive.
    """
    if length <= 0:
        raise ValueError("length must be positive")
    return bytes(_hkdf_sha256_expand(prk, info, length))


def build_secret() -> str | None:
    """Return the build-time injected vendor secret, if the build has one.

    Release builds compiled by CI embed the secret in the kernel.  Source
    builds and local development return ``None`` so callers can fall back to
    their own configuration.

    Returns:
        The injected secret as text, or ``None`` when unavailable.
    """
    try:
        value = _ea_build_secret()
    except Exception:
        return None
    return value or None
