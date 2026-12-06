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

//! Cross-platform shell execution with automatic output-encoding detection.
//!
//! On Windows the command runs through `cmd /U /C`. The `/U` flag makes
//! `cmd`'s own built-in commands emit UTF-16LE; external programs ignore it and
//! write their native encoding, so the output is decoded by probing for UTF-16LE
//! and falling back to UTF-8 (see [`decode_win`]). On Unix the command runs
//! through `sh -c`, whose output is decoded as UTF-8.

use serde::{Deserialize, Serialize};
use std::sync::mpsc;
use std::thread;
use std::time::Duration;

/// Outcome of a shell command: both captured streams and the exit code.
#[derive(Serialize, Deserialize, Debug)]
pub struct ShellResult {
    /// Captured standard output, decoded to UTF-8 (or from UTF-16LE on Windows).
    pub stdout: String,
    /// Captured standard error, decoded the same way as `stdout`.
    pub stderr: String,
    /// Process exit code, or `-1` when the process could not be waited on.
    pub exit_code: i32,
}

/// Run `command` in the platform shell, capturing both output streams and the
/// exit code.
///
/// `cwd` optionally sets the working directory; `timeout_secs` bounds how long
/// the call waits for the process to finish. Output is decoded to Unicode
/// automatically (see [`decode_win`] on Windows).
///
/// # Errors
///
/// Returns an error if the process cannot be spawned or if it exceeds
/// `timeout_secs`. A non-zero exit code is *not* an error — it is reported in
/// [`ShellResult::exit_code`].
pub fn execute_shell(
    command: &str,
    cwd: Option<&str>,
    timeout_secs: u64,
) -> Result<ShellResult, String> {
    #[cfg(target_os = "windows")]
    {
        let mut cmd = std::process::Command::new("cmd.exe");
        cmd.arg("/U");  // UTF-16LE output — preserves all Unicode
        cmd.arg("/C");
        cmd.arg(command);
        use std::os::windows::process::CommandExt as _;
        cmd.creation_flags(0x08000000);
        cmd.stdout(std::process::Stdio::piped());
        cmd.stderr(std::process::Stdio::piped());
        if let Some(dir) = cwd {
            cmd.current_dir(dir);
        }
        let (tx, rx) = mpsc::channel();
        thread::spawn(move || {
            let _ = tx.send(cmd.output());
        });
        let output = rx
            .recv_timeout(Duration::from_secs(timeout_secs))
            .map_err(|_| format!("Timed out after {timeout_secs}s"))?
            .map_err(|e| format!("{e}"))?;
        return Ok(ShellResult {
            stdout: decode_win(&output.stdout),
            stderr: decode_win(&output.stderr),
            exit_code: output.status.code().unwrap_or(-1),
        });
    }

    #[cfg(not(target_os = "windows"))]
    {
        let mut cmd = std::process::Command::new("sh");
        cmd.arg("-c");
        cmd.arg(command);
        cmd.stdout(std::process::Stdio::piped());
        cmd.stderr(std::process::Stdio::piped());
        if let Some(dir) = cwd {
            cmd.current_dir(dir);
        }
        let (tx, rx) = mpsc::channel();
        thread::spawn(move || {
            let _ = tx.send(cmd.output());
        });
        let output = rx
            .recv_timeout(Duration::from_secs(timeout_secs))
            .map_err(|_| format!("Timed out after {timeout_secs}s"))?
            .map_err(|e| format!("{e}"))?;
        Ok(ShellResult {
            stdout: String::from_utf8_lossy(&output.stdout).into_owned(),
            stderr: String::from_utf8_lossy(&output.stderr).into_owned(),
            exit_code: output.status.code().unwrap_or(-1),
        })
    }
}

/// Decode raw Windows command output, detecting UTF-16LE and falling back to UTF-8.
///
/// `cmd /U` emits UTF-16LE for its built-in commands (`echo`, `dir`, …), but
/// external programs (`git`, `python`, `node`) ignore `/U` and write their own
/// encoding, typically ASCII or UTF-8. UTF-16LE is detected by the hallmark of
/// ASCII-in-UTF-16LE: an even byte length with a zero high byte on every code
/// unit across the sampled prefix.
#[cfg(target_os = "windows")]
fn decode_win(raw: &[u8]) -> String {
    // ``cmd /U`` produces UTF-16LE for built-in commands (echo, dir, etc.)
    // but external programs (git, python, node) output their own encoding,
    // typically ASCII or UTF-8.  Detect UTF-16LE by checking whether every
    // other byte is zero — the hallmark of ASCII in UTF-16LE encoding.
    let looks_utf16 = raw.len() >= 2 && raw.len() % 2 == 0 && {
        // Check the first ~40 u16 values: if every high byte is zero,
        // this is ASCII output from cmd /U (which produces UTF-16LE).
        // External tools (git, python) ignore /U and produce UTF-8/ASCII,
        // where the first 40 bytes won't have this alternating-zero pattern.
        let min_len = raw.len().min(80);
        (0..min_len).step_by(2).all(|i| raw[i + 1] == 0)
    };

    if looks_utf16 {
        let u16: Vec<u16> = raw
            .windows(2)
            .step_by(2)
            .map(|c| u16::from_le_bytes([c[0], c[1]]))
            .collect();
        String::from_utf16_lossy(&u16)
    } else {
        String::from_utf8_lossy(raw).into_owned()
    }
}
