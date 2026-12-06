//! Copyright © 2025-2026 Wenze Wei. All Rights Reserved.
//!
//! This file is part of Encre Agent.
//! The Encre Agent project belongs to the Dunimd Team.
//!
//! Licensed under the Apache License, Version 2.0 (the "License");
//! You may not use this file except in compliance with the License.
//! You may obtain a copy of the License at
//!
//!     http://www.apache.org/licenses/LICENSE-2.0
//!
//! Unless required by applicable law or agreed to in writing, software
//! distributed under the License is distributed on an "AS IS" BASIS,
//! WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
//! See the License for the specific language governing permissions and
//! limitations under the License.
//!
//! DISCLAIMER: Users must comply with applicable AI regulations.
//! Non-compliance may result in service termination or legal liability.

//! Path-containment kernels shared by the builtin file tools' path guard and
//! the process sandbox: workspace containment, session-files resolution, and
//! the write-blacklist verdict.
//!
//! Resolution semantics intentionally match Python's `pathlib` / `os.path`
//! behaviour — including Windows quirks (`os.path.isabs` vs
//! `Path.is_absolute`, drive-inheriting joins, case-insensitive containment)
//! — so the native guard and any Python-side path logic agree on the same
//! result. Human-readable messages are composed on the Python side; this
//! module returns a structured verdict kind instead.

use std::env;
use std::path::{Component, Path, PathBuf};

use crate::permission::matches_immune_path;

/// Structured verdict returned to Python as a `(kind, detail, resolved)` tuple.
///
/// `kind` selects the outcome:
/// - `0` — allowed; `resolved` holds the normalized absolute path.
/// - `1` — more information required (defensive); emitted for a blank path.
/// - `2` — traversal attempt; a `..` segment appeared in the raw path.
/// - `3` — invalid path (reserved).
/// - `4` — outside every workspace root; `resolved` holds the resolved path.
/// - `5` — protected write target; `detail` describes the protected area and
///   `resolved` holds the offending path.
pub type PathVerdict = (u8, String, String);

// ---------------------------------------------------------------------------
// Lexical path primitives that reproduce Python pathlib / os.path semantics
// (verbatim-prefix stripping, normalization, absoluteness, joins,
// case-insensitive containment, `~` expansion, virtual-prefix stripping).
// ---------------------------------------------------------------------------

/// Strip the Windows verbatim prefix (`\\?\`) that `canonicalize` emits.
fn strip_verbatim(p: PathBuf) -> PathBuf {
    let s = p.as_os_str().to_string_lossy();
    if let Some(rest) = s.strip_prefix(r"\\?\UNC\") {
        PathBuf::from(format!(r"\\{rest}"))
    } else if let Some(rest) = s.strip_prefix(r"\\?\") {
        PathBuf::from(rest)
    } else {
        p
    }
}

/// Lexically collapse `.` and `..` components (root-aware), mirroring the
/// non-symlink part of Python's `resolve(strict=False)`.
fn lexical_normalize(p: &Path) -> PathBuf {
    let mut out = PathBuf::new();
    for comp in p.components() {
        match comp {
            Component::CurDir => {}
            Component::ParentDir => {
                // Never pop through the root (Python clamps at `/` too).
                out.pop();
            }
            c => out.push(c.as_os_str()),
        }
    }
    out
}

/// Lenient resolution: lexical normalization followed by canonicalizing the
/// longest existing ancestor (Python `Path.resolve(strict=False)`).
pub fn resolve_lenient(p: &Path) -> PathBuf {
    let norm = lexical_normalize(p);
    if let Ok(c) = norm.canonicalize() {
        return strip_verbatim(c);
    }
    for anc in norm.ancestors().skip(1) {
        if let Ok(c) = anc.canonicalize() {
            let rest = norm.strip_prefix(anc).unwrap_or(norm.as_path());
            return strip_verbatim(c).join(rest);
        }
    }
    norm
}

/// `os.path.isabs` semantics: on Windows a rooted path counts as absolute
/// even without a drive, which is exactly `Path::has_root`.
fn os_isabs(p: &Path) -> bool {
    p.has_root()
}

/// `PurePath.is_absolute()` semantics: on Windows this requires BOTH a drive
/// prefix and a root (`/foo` alone is NOT absolute), unlike `os.path.isabs`.
fn path_is_absolute(p: &Path) -> bool {
    #[cfg(windows)]
    {
        let has_drive = p
            .components()
            .any(|c| matches!(c, Component::Prefix(_)));
        has_drive && p.has_root()
    }
    #[cfg(not(windows))]
    {
        p.is_absolute()
    }
}

/// `Path.__truediv__` semantics, including the Windows case where a rooted
/// but driveless right side (`/workspace/x`) inherits the base's drive.
fn join_python(base: &Path, rel: &Path) -> PathBuf {
    #[cfg(windows)]
    {
        let has_drive = rel
            .components()
            .any(|c| matches!(c, Component::Prefix(_)));
        if has_drive {
            return rel.to_path_buf();
        }
        if rel.has_root() {
            // Inherit the base drive (if any), then the rooted remainder.
            if let Some(drive) = base.components().find_map(|c| {
                if let Component::Prefix(p) = c {
                    Some(p.as_os_str().to_string_lossy().into_owned())
                } else {
                    None
                }
            }) {
                let s = rel.to_string_lossy();
                return PathBuf::from(format!("{drive}{s}"));
            }
            return rel.to_path_buf();
        }
        base.join(rel)
    }
    #[cfg(not(windows))]
    {
        if rel.is_absolute() {
            rel.to_path_buf()
        } else {
            base.join(rel)
        }
    }
}

/// Case-insensitive (on Windows) containment mirroring `relative_to`:
/// true when *child* equals or lives below *root*.
pub fn is_under(child: &Path, root: &Path) -> bool {
    #[cfg(windows)]
    {
        let mut ci = child.components();
        let mut ri = root.components();
        loop {
            match (ri.next(), ci.next()) {
                (None, _) => return true,
                (Some(r), Some(c)) => {
                    if !os_str_eq_ci(&r.as_os_str().to_string_lossy(), &c.as_os_str().to_string_lossy()) {
                        return false;
                    }
                }
                (Some(_), None) => return false,
            }
        }
    }
    #[cfg(not(windows))]
    {
        child.starts_with(root)
    }
}

/// Case-insensitive ASCII/Unicode lowercase equality for OS string slices,
/// used by the Windows containment walk.
#[cfg(windows)]
fn os_str_eq_ci(a: &str, b: &str) -> bool {
    a.chars()
        .flat_map(|c| c.to_lowercase())
        .eq(b.chars().flat_map(|c| c.to_lowercase()))
}

/// Python `os.path.expanduser` for the common cases: `~`, `~/...`, `~\...`.
/// `~user` forms are left untouched (they need a platform account lookup).
fn expanduser(path: &str) -> String {
    let (tilded, rest) = if path == "~" {
        (true, "")
    } else if let Some(r) = path.strip_prefix("~/") {
        (true, r)
    } else if let Some(r) = path.strip_prefix("~\\") {
        (true, r)
    } else {
        (false, path)
    };
    if !tilded {
        return path.to_string();
    }
    let home = if cfg!(windows) {
        env::var("USERPROFILE").ok().or_else(|| {
            match (env::var("HOMEDRIVE"), env::var("HOMEPATH")) {
                (Ok(d), Ok(p)) => Some(format!("{d}{p}")),
                _ => None,
            }
        })
    } else {
        env::var("HOME").ok()
    };
    match home {
        Some(h) if !rest.is_empty() => {
            let mut p = PathBuf::from(h);
            p.push(rest);
            p.to_string_lossy().into_owned()
        }
        Some(h) => h,
        None => path.to_string(),
    }
}

/// Strip the model's virtual `/workspace/` prefix, if present (string-level,
/// as the Python helpers do).
fn strip_virtual(file_path: &str) -> String {
    let normalized = file_path.replace('\\', "/");
    if let Some(rest) = normalized.strip_prefix("/workspace/") {
        rest.to_string()
    } else if normalized == "/workspace" {
        ".".to_string()
    } else {
        file_path.to_string()
    }
}

// ---------------------------------------------------------------------------
// Containment-resolution kernels: workspace-relative and session-files
// resolution with escape detection, used by the file tools and the sandbox.
// ---------------------------------------------------------------------------

/// Resolves *file_path* relative to the workspace directory, returning the
/// resolved absolute path, or an empty string when the path escapes the
/// workspace.
pub fn resolve_workspace(file_path: &str, workspace: &str) -> String {
    let workspace_abs = resolve_lenient(Path::new(workspace));

    let mut p = PathBuf::from(file_path);
    if path_is_absolute(&p) {
        let path_str = p.to_string_lossy().replace('\\', "/");
        if path_str.starts_with("/workspace/") || path_str == "/workspace" {
            p = if path_str.len() > 11 {
                PathBuf::from(&path_str[11..])
            } else {
                PathBuf::from(".")
            };
        }
    }

    let resolved = if path_is_absolute(&p) {
        resolve_lenient(&p)
    } else {
        let joined = join_python(&workspace_abs, &p);
        resolve_lenient(&joined)
    };
    if !is_under(&resolved, &workspace_abs) {
        return String::new();
    }
    resolved.to_string_lossy().into_owned()
}

/// Resolves *file_path* into the session files directory.  Absolute paths
/// pass through unchanged; relative paths resolve against *files_dir* with
/// containment and symlink-escape checks.  Returns the absolute path or an
/// empty string when the path is unsafe.
pub fn resolve_session_files(file_path: &str, files_dir: &str) -> String {
    let p_str = strip_virtual(file_path);
    let p = PathBuf::from(&p_str);
    let files_abs = resolve_lenient(Path::new(files_dir));

    if path_is_absolute(&p) {
        // User/context-specified locations pass through as-is, normalizing
        // separators the way Python's `str(Path(...))` does.
        return if cfg!(windows) {
            p_str.replace('/', "\\")
        } else {
            p_str
        };
    }

    let resolved = resolve_lenient(&join_python(&files_abs, &p));
    if !is_under(&resolved, &files_abs) {
        return String::new();
    }
    // Symlink escape check: an existing symlink inside the directory must
    // still resolve inside it.
    if let Ok(meta) = std::fs::symlink_metadata(&resolved) {
        if meta.file_type().is_symlink() {
            match resolved.canonicalize() {
                Ok(target) => {
                    if !is_under(&strip_verbatim(target), &files_abs) {
                        return String::new();
                    }
                }
                Err(_) => return String::new(),
            }
        }
    }
    resolved.to_string_lossy().into_owned()
}

// ---------------------------------------------------------------------------
// Write-blacklist verdict kernel: protected system directories + immune
// paths, surfaced through `validate_path`.
// ---------------------------------------------------------------------------

/// System directories that writes must never target, matched against the
/// first path component (lowercased) below the anchor. Windows list.
const WINDOWS_PROTECTED_DIRS: &[&str] = &[
    "windows",
    "program files",
    "program files (x86)",
    "programdata",
];
/// POSIX counterpart of [`WINDOWS_PROTECTED_DIRS`] (no leading slash; the
/// caller formats the display string).
const POSIX_PROTECTED_DIRS: &[&str] = &[
    "etc", "boot", "usr", "bin", "sbin", "lib", "lib64", "dev", "proc", "sys",
];

/// First path component below the anchor, lowercased (empty for paths that
/// consist only of the anchor).
fn first_component_lower(resolved: &Path) -> String {
    resolved
        .components()
        .skip_while(|c| !matches!(c, Component::Normal(_)))
        .next()
        .map(|c| c.as_os_str().to_string_lossy().to_lowercase())
        .unwrap_or_default()
}

/// Whether the path carries a Windows drive / prefix component.
fn has_drive(resolved: &Path) -> bool {
    resolved
        .components()
        .any(|c| matches!(c, Component::Prefix(_)))
}

/// Full path-guard verdict for a builtin file-tool operation.  See the
/// `PathVerdict` type alias for the kind codes.
pub fn validate_path(
    path: &str,
    _tool: &str,
    for_write: bool,
    workspace_roots: Vec<String>,
    extra_paths: Vec<String>,
) -> PathVerdict {
    if path.trim().is_empty() {
        return (1, String::new(), String::new());
    }

    let mut roots: Vec<PathBuf> = Vec::new();
    for root in &workspace_roots {
        roots.push(resolve_lenient(Path::new(root)));
    }

    let raw = path.trim().trim_matches(|c| c == '\'' || c == '"').to_string();
    if raw.replace('\\', "/").split('/').any(|seg| seg == "..") {
        return (2, String::new(), String::new());
    }

    let expanded = expanduser(&raw);
    let expanded_path = PathBuf::from(&expanded);
    let resolved = if !roots.is_empty() && !os_isabs(&expanded_path) {
        resolve_lenient(&join_python(&roots[0], &expanded_path))
    } else {
        resolve_lenient(&expanded_path)
    };

    if !roots.is_empty() {
        let contained = roots.iter().any(|r| is_under(&resolved, r));
        let exempt = extra_paths
            .iter()
            .any(|raw| is_under(&resolved, Path::new(raw)));
        if !contained && !exempt {
            return (4, resolved.to_string_lossy().into_owned(), String::new());
        }
    }

    if for_write {
        let resolved_str = resolved.to_string_lossy().into_owned();
        if let Some(hit) = matches_immune_path(&resolved_str) {
            return (5, format!("immune path ({hit})"), resolved_str);
        }
        let first = first_component_lower(&resolved);
        if has_drive(&resolved) {
            if WINDOWS_PROTECTED_DIRS.contains(&first.as_str()) {
                return (5, format!("Windows system directory ({first})"), resolved_str);
            }
        } else if POSIX_PROTECTED_DIRS.contains(&first.as_str()) {
            return (5, format!("system directory (/{first})"), resolved_str);
        }
    }

    (0, String::new(), resolved.to_string_lossy().into_owned())
}
