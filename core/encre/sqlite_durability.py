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

from __future__ import annotations

"""SQLite durability helpers shared by the store databases.

The response-store and session databases prefer WAL mode: readers can run
concurrently with a writer and it is SQLite's fastest journal mode.  WAL relies
on shared-memory mapping and file locking, which network filesystems (NFS, SMB)
and some FUSE mounts do not provide; on such mounts
``PRAGMA journal_mode=WAL`` either leaves the connection on whatever mode it
already had or raises.

:func:`apply_wal_with_fallback` asks for WAL, confirms the mode really changed,
and otherwise walks a list of progressively safer journal modes so the database
still works -- without WAL's concurrency -- rather than aborting at startup.

The module deliberately carries its own name: ``encre.storage`` belongs to the
harness store package (``harness/encre/storage/``), so a product module named
``core/encre/storage.py`` would shadow it inside the shared namespace.
"""

import sqlite3

try:
    from encre import get_logger

    logger = get_logger(__name__)
except Exception:  # pragma: no cover - logging init is best-effort
    import logging

    logger = logging.getLogger(__name__)

__all__ = ["apply_wal_with_fallback", "apply_durability_pragmas"]

# Journal modes tried, in this order, when WAL is unavailable.  TRUNCATE and
# PERSIST keep the rollback journal on disk, so committed data survives a
# crash; DELETE is SQLite's own default; MEMORY is the last resort and suits
# read-mostly or temporary stores.
_WAL_FALLBACKS = ("TRUNCATE", "PERSIST", "DELETE", "MEMORY")

_BUSY_TIMEOUT_MS = 5000


def _try_journal_mode(conn: sqlite3.Connection, mode: str) -> str | None:
    """Ask SQLite to switch to *mode* and report the mode it ends up using.

    Args:
        conn: Connection to configure.
        mode: Journal mode name to request, for example ``"WAL"``.

    Returns:
        The mode SQLite reports afterwards, lowercased; ``None`` when the
        pragma could not run at all, as on a read-only database.
    """
    try:
        cursor = conn.execute(f"PRAGMA journal_mode={mode}")
        row = cursor.fetchone()
        return str(row[0]).lower() if row and row[0] is not None else None
    except (sqlite3.OperationalError, sqlite3.DatabaseError):
        return None
    finally:
        try:
            conn.commit()
        except Exception:
            pass


def _safe_pragma(conn: sqlite3.Connection, statement: str) -> None:
    """Run a pragma best-effort, swallowing the errors a locked or read-only db raises."""
    try:
        conn.execute(statement)
        conn.commit()
    except Exception:
        pass


def apply_wal_with_fallback(conn: sqlite3.Connection | None, db_label: str = "") -> str:
    """Enable WAL on *conn*, falling back to safer journal modes when it is unsupported.

    The function requests ``WAL`` and, when the database does not report it as
    active, walks :data:`_WAL_FALLBACKS` in order and takes the first journal
    mode the connection accepts.  Rollback-journal modes run with
    ``synchronous=FULL`` (unlike WAL's ``NORMAL``) so committed data survives a
    crash, and every successful path also applies the shared durability
    pragmas from :func:`apply_durability_pragmas`.

    Args:
        conn: An open :class:`sqlite3.Connection`, or ``None``.
        db_label: Human-readable name used in log messages, for example
            ``"response_store.db"``.

    Returns:
        The journal mode actually applied, lowercased (``"wal"``,
        ``"truncate"``, ...); ``"unknown"`` when *conn* is ``None``; and
        ``"default"`` when even the fallback pragmas were rejected.
    """
    label = db_label or "sqlite"

    if conn is None:
        return "unknown"

    if _try_journal_mode(conn, "WAL") == "wal":
        _safe_pragma(conn, "PRAGMA synchronous=NORMAL")
        apply_durability_pragmas(conn)
        logger.debug("Enabled WAL journal mode on %s", label)
        return "wal"

    for fallback in _WAL_FALLBACKS:
        if _try_journal_mode(conn, fallback) is not None:
            # A rollback journal only survives a crash with FULL synchronisation.
            _safe_pragma(conn, "PRAGMA synchronous=FULL")
            apply_durability_pragmas(conn)
            logger.warning(
                "WAL unavailable on %s (likely a network/FUSE filesystem); "
                "using %s journal mode instead",
                label,
                fallback,
            )
            return fallback.lower()

    _safe_pragma(conn, "PRAGMA synchronous=FULL")
    apply_durability_pragmas(conn)
    logger.warning("Could not set any journal mode on %s; using defaults", label)
    return "default"


def apply_durability_pragmas(conn: sqlite3.Connection | None) -> None:
    """Apply the connection-level pragmas that every journal mode shares.

    Installs a busy timeout so a briefly locked database waits for the lock
    instead of raising ``database is locked`` straight away.

    Args:
        conn: Connection to configure.  ``None`` is a no-op, so callers may
            hand over a possibly-empty handle without checking first.
    """
    if conn is None:
        return
    _safe_pragma(conn, f"PRAGMA busy_timeout={_BUSY_TIMEOUT_MS}")
