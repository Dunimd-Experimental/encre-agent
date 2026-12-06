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

//! Bash command static-analysis kernel for the harness safety layer:
//! shlex-compatible tokenization, unicode homoglyph detection, evasion
//! pattern matching, and danger-level classification.
//!
//! The dangerous-command blacklist itself lives in the permission engine and
//! is consulted in-process; human-readable detail strings are composed on the
//! Python side from the structured verdict returned here.

use std::sync::OnceLock;

use crate::permission::permission_dangerous_matches;

// ---------------------------------------------------------------------------
// Verdict shape: danger levels, structural flag bits, and the BashVerdict
// payload returned to the harness safety layer.
// ---------------------------------------------------------------------------

/// Danger level for a command, matching the Python `DangerLevel` ordering.
pub const LEVEL_SAFE: u8 = 0;
/// Low-severity command.
pub const LEVEL_LOW: u8 = 1;
/// Medium-severity command.
pub const LEVEL_MEDIUM: u8 = 2;
/// High-severity command.
pub const LEVEL_HIGH: u8 = 3;
/// Critical-severity command.
pub const LEVEL_CRITICAL: u8 = 4;

/// Command performs shell substitution (`$(...)`, backticks, process subst).
pub const F_SUBSTITUTION: u16 = 1 << 0;
/// Command redirects I/O (`>`, `>>`, `<`).
pub const F_REDIRECT: u16 = 1 << 1;
/// Command contains a pipe.
pub const F_PIPE: u16 = 1 << 2;
/// Command chains multiple statements (`;`, `&`).
pub const F_CHAINED: u16 = 1 << 3;
/// Command touches the network.
pub const F_NETWORK: u16 = 1 << 4;
/// Command writes to the filesystem.
pub const F_FILE_WRITE: u16 = 1 << 5;
/// Command modifies system state.
pub const F_SYS_MOD: u16 = 1 << 6;
/// Command attempts privilege escalation.
pub const F_PRIV_ESC: u16 = 1 << 7;
/// Command uses encoding / obfuscation.
pub const F_ENCODED: u16 = 1 << 8;
/// Command contains homoglyph or format characters.
pub const F_HOMOGLYPH: u16 = 1 << 9;

/// Path-variable manipulation signal (`${PATH:...}`, etc.).
pub const S_PATH_VAR_MANIP: u16 = 1 << 0;
/// Direct `IFS=` assignment signal.
pub const S_IFS_MANIP: u16 = 1 << 1;
/// `${IFS}` / `$IFS` reference signal.
pub const S_IFS_REFERENCE: u16 = 1 << 2;
/// Backslash-fragment obfuscation signal.
pub const S_BACKSLASH_FRAGMENT: u16 = 1 << 3;
/// Brace-expansion signal.
pub const S_BRACE_EXPANSION: u16 = 1 << 4;

/// shlex outcome: tokenization succeeded.
pub const SHLEX_OK: u8 = 0;
/// shlex failed on an unbalanced quote family.
pub const SHLEX_UNBALANCED_QUOTE: u8 = 1;
/// shlex failed on other malformed input (injection-classed).
pub const SHLEX_INJECTION: u8 = 2;

/// One suspicious character: `(codepoint, char position, is_format)` where
/// `is_format` distinguishes Unicode `Cf` format characters from other
/// control characters.
pub type HomoglyphHit = (u32, u32, bool);

/// Structured analysis verdict returned by [`analyze_bash_command`].
///
/// `flags` carries the caller-visible structural bitmap (the `F_*` bits);
/// `signals` carries internal evasion signals (the `S_*` bits) that feed
/// detail strings but are not surfaced as flags on their own.
pub struct BashVerdict {
    pub danger_level: u8,
    pub injection_detected: bool,
    pub flags: u16,
    pub signals: u16,
    pub subcommands: Vec<String>,
    pub shlex_error: u8,
    pub shlex_error_msg: String,
    pub homoglyphs: Vec<HomoglyphHit>,
    pub lone_cr: Vec<u32>,
    /// `(severity, category, pattern)` blacklist verdicts.
    pub danger_hits: Vec<(String, String, String)>,
}

// ---------------------------------------------------------------------------
// Compiled patterns (Python `re` semantics preserved: `(?s)` DOTALL, `(?i)`
// case-insensitive, and a manually emulated lookahead for IFS references).
// ---------------------------------------------------------------------------

/// The lazily-compiled evasion / substitution regexes applied to a command.
struct Patterns {
    command_substitution_dollar: regex::Regex,  // (?s) DOTALL
    command_substitution_backtick: regex::Regex,
    process_substitution: regex::Regex,
    fork_bomb: regex::Regex, // (?i)
    path_var_manip: regex::Regex, // (?i)
    ifs_manip: regex::Regex, // (?i)
    brace_expansion: regex::Regex,
    ifs_reference: regex::Regex, // (?i), lookahead emulated manually
    backslash_fragment: regex::Regex,
    chained_dangerous: regex::Regex, // (?i)
    network_tools: regex::Regex, // (?i)
}

/// Lazily compile and return the shared pattern set (built once per process).
fn patterns() -> &'static Patterns {
    static PATS: OnceLock<Patterns> = OnceLock::new();
    PATS.get_or_init(|| Patterns {
        command_substitution_dollar: regex::Regex::new(r"(?s)\$\(.+\)")
            .expect("valid pattern"),
        command_substitution_backtick: regex::Regex::new(r"`[^`]+`")
            .expect("valid pattern"),
        process_substitution: regex::Regex::new(r"[<(]\([^)]+\)")
            .expect("valid pattern"),
        fork_bomb: regex::Regex::new(r"(?i):\(\)\s*\{[^}]*:\|[^}]*:[^}]*\}")
            .expect("valid pattern"),
        path_var_manip: regex::Regex::new(r"(?i)\$\{(?:PATH|HOME|SHELL|IFS)[:#%/]")
            .expect("valid pattern"),
        ifs_manip: regex::Regex::new(r"(?i)\bIFS\s*=").expect("valid pattern"),
        brace_expansion: regex::Regex::new(r"\{[^{}]*,[^{}]*\}")
            .expect("valid pattern"),
        ifs_reference: regex::Regex::new(r"(?i)\$\{?IFS\}?").expect("valid pattern"),
        backslash_fragment: regex::Regex::new(r"[A-Za-z]\\[A-Za-z]")
            .expect("valid pattern"),
        chained_dangerous: regex::Regex::new(
            r"(?i)[;&](?:\s*\n?\s*)(?:rm|dd|mkfs|chmod|chown|kill|reboot|shutdown)",
        )
        .expect("valid pattern"),
        network_tools: regex::Regex::new(r"(?i)\b(curl|wget|nc|ncat|socat)\s")
            .expect("valid pattern"),
    })
}

// ---------------------------------------------------------------------------
// shlex.split(command) port (posix mode, no comments, no punctuation chars)
// ---------------------------------------------------------------------------

/// Tokenizer state machine states for the `shlex.split` (posix) port.
#[derive(Clone, Copy, PartialEq)]
enum TokState {
    Start,
    Word,
    Single,
    Double,
    Escape,
}

/// Python `shlex.split` (posix) port.  Returns the tokens, or the exact
/// `ValueError` message Python would raise (used for error bucketing).
fn shlex_split(command: &str) -> Result<Vec<String>, String> {
    let mut tokens: Vec<String> = Vec::new();
    let mut token = String::new();
    let mut state = TokState::Start;
    // Where the tokenizer returns after an escape completes.  Only two
    // origins matter: mid-word / word-start escapes resume accumulation,
    // and double-quote escapes return to the quote.
    let mut escapedstate = TokState::Word;

    for ch in command.chars() {
        match state {
            TokState::Start => {
                if ch == ' ' || ch == '\t' || ch == '\r' || ch == '\n' {
                    if !token.is_empty() {
                        tokens.push(std::mem::take(&mut token));
                    }
                } else if ch == '\'' {
                    state = TokState::Single;
                } else if ch == '"' {
                    state = TokState::Double;
                } else if ch == '\\' {
                    escapedstate = TokState::Word;
                    state = TokState::Escape;
                } else {
                    token.push(ch);
                    state = TokState::Word;
                }
            }
            TokState::Word => {
                if ch == ' ' || ch == '\t' || ch == '\r' || ch == '\n' {
                    tokens.push(std::mem::take(&mut token));
                    state = TokState::Start;
                } else if ch == '\'' {
                    state = TokState::Single;
                } else if ch == '"' {
                    state = TokState::Double;
                } else if ch == '\\' {
                    escapedstate = TokState::Word;
                    state = TokState::Escape;
                } else {
                    token.push(ch);
                }
            }
            TokState::Single => {
                if ch == '\'' {
                    state = TokState::Word;
                } else {
                    token.push(ch);
                }
            }
            TokState::Double => {
                if ch == '"' {
                    state = TokState::Word;
                } else if ch == '\\' {
                    escapedstate = TokState::Double;
                    state = TokState::Escape;
                } else {
                    token.push(ch);
                }
            }
            TokState::Escape => {
                // In double quotes only `\"` / `\\` drop the backslash; any
                // other escaped char keeps it literally.
                if escapedstate == TokState::Double && ch != '"' && ch != '\\' {
                    token.push('\\');
                }
                token.push(ch);
                state = escapedstate;
            }
        }
    }

    match state {
        TokState::Escape => Err("No escaped character".to_string()),
        TokState::Single | TokState::Double => Err("No closing quotation".to_string()),
        TokState::Start => {
            if !token.is_empty() {
                tokens.push(token);
            }
            Ok(tokens)
        }
        TokState::Word => {
            tokens.push(token);
            Ok(tokens)
        }
    }
}

/// Python shlex `ValueError` message -> failure kind.
fn shlex_error_kind(msg: &str) -> u8 {
    let lowered = msg.to_lowercase();
    if lowered.contains("quot") || lowered.contains("no escaped character")
        || lowered.contains("unterminated")
    {
        SHLEX_UNBALANCED_QUOTE
    } else {
        SHLEX_INJECTION
    }
}

/// Extracts the subcommands from a token list: keeps tokens without a leading
/// `-` (unless it is an explicit `--`) and without a `/` in the first two characters.
fn extract_subcommands(tokens: &[String]) -> Vec<String> {
    let mut out = Vec::new();
    for tok in tokens {
        let prefix: String = tok.chars().take(2).collect();
        if (!tok.starts_with('-') && !prefix.contains('/')) || tok.starts_with("--") {
            out.push(tok.clone());
        }
    }
    out
}

// ---------------------------------------------------------------------------
// Layer 2: unicode format / control characters
// ---------------------------------------------------------------------------

/// Unicode `Cf` (format) ranges, hardcoded (a small, stable set).
const CF_RANGES: &[(u32, u32)] = &[
    (0x00AD, 0x00AD),
    (0x0600, 0x0605),
    (0x061C, 0x061C),
    (0x06DD, 0x06DD),
    (0x070F, 0x070F),
    (0x08E2, 0x08E2),
    (0x180E, 0x180E),
    (0x200B, 0x200F),
    (0x202A, 0x202E),
    (0x2060, 0x2064),
    (0x2066, 0x206F),
    (0xFEFF, 0xFEFF),
    (0xFFF9, 0xFFFB),
    (0x110BD, 0x110BD),
    (0x110CD, 0x110CD),
    (0x13430, 0x1343F),
    (0x1BCA0, 0x1BCA3),
    (0x1D173, 0x1D17A),
    (0xE0001, 0xE0001),
    (0xE0020, 0xE007F),
];

/// Whether a scalar codepoint falls in the hardcoded Unicode `Cf` (format)
/// ranges used to detect invisible / directional formatting tricks.
fn is_format_char(cp: u32) -> bool {
    CF_RANGES.iter().any(|&(lo, hi)| cp >= lo && cp <= hi)
}

/// Collect every suspicious character in `command`: Unicode format chars
/// (`is_format = true`) and non-newline/tab control chars (`is_format = false`).
fn homoglyph_hits(command: &str) -> Vec<HomoglyphHit> {
    let mut hits = Vec::new();
    for (i, ch) in command.chars().enumerate() {
        let cp = ch as u32;
        if is_format_char(cp) {
            hits.push((cp, i as u32, true));
        } else if ch.is_control() && ch != '\n' && ch != '\r' && ch != '\t' {
            hits.push((cp, i as u32, false));
        }
    }
    hits
}

/// A lone carriage return (not part of CRLF) hides content from reviewers.
fn lone_cr_positions(command: &str) -> Vec<u32> {
    let chars: Vec<char> = command.chars().collect();
    chars
        .iter()
        .enumerate()
        .filter(|&(i, ch)| {
            *ch == '\r'
                && (i + 1 >= chars.len() || chars[i + 1] != '\n')
        })
        .map(|(i, _)| i as u32)
        .collect()
}

// ---------------------------------------------------------------------------
// Evasion helpers
// ---------------------------------------------------------------------------

/// Blank quoted spans (and the quote characters) so evasion regexes only see
/// the parts bash parses as code.  Port of the Python `_strip_quoted_spans`.
fn strip_quoted_spans(command: &str) -> String {
    let mut out = String::with_capacity(command.len());
    let mut quote = ' ';
    for ch in command.chars() {
        if quote != ' ' {
            if ch == quote {
                quote = ' ';
            }
            out.push(' ');
        } else if ch == '\'' || ch == '"' {
            quote = ch;
            out.push(' ');
        } else {
            out.push(ch);
        }
    }
    out
}

/// `${IFS}` / `$IFS` reference detection with the negative lookahead
/// `(?![A-Za-z0-9_])` emulated manually (Rust regex has no lookaround).
/// A match ending in `}` always backtracks to a hit (the next char after the
/// optional `}` fails the class, so Python drops the `}` and matches).
fn ifs_reference_hit(unquoted: &str) -> bool {
    let re = &patterns().ifs_reference;
    for m in re.find_iter(unquoted) {
        if m.as_str().ends_with('}') {
            return true;
        }
        match unquoted[m.end()..].chars().next() {
            Some(c) if c.is_ascii_alphanumeric() || c == '_' => {}
            _ => return true,
        }
    }
    false
}

// ---------------------------------------------------------------------------
// Blacklist bridge: the permission engine is the single source of truth for
// dangerous-command patterns; these helpers translate its verdicts into local
// flag bits and severity levels.
// ---------------------------------------------------------------------------

/// Map an engine danger category to the structural flag bits it implies
/// (mirrors the Python `_DANGER_CATEGORY_FLAGS` table).
fn category_flags(category: &str) -> u16 {
    match category {
        "fs" => F_FILE_WRITE,
        "priv-esc" => F_PRIV_ESC | F_SYS_MOD,
        "shell" | "remote-exec" | "exfil" => F_NETWORK,
        "network" => F_NETWORK | F_SYS_MOD,
        "obfuscation" => F_ENCODED,
        "system" | "package" | "persistence" | "power" => F_SYS_MOD,
        _ => 0,
    }
}

/// Numeric sort order for an engine severity string (unknown severities rank
/// just above `safe`).
fn severity_order(severity: &str) -> i32 {
    match severity {
        "safe" => 0,
        "low" => 1,
        "medium" => 2,
        "high" => 3,
        "critical" => 4,
        _ => 1,
    }
}

/// Map an engine severity string to its danger-level constant (unknown
/// severities are treated as high by default).
fn severity_level(severity: &str) -> u8 {
    match severity {
        "safe" => LEVEL_SAFE,
        "low" => LEVEL_LOW,
        "medium" => LEVEL_MEDIUM,
        "high" => LEVEL_HIGH,
        "critical" => LEVEL_CRITICAL,
        _ => LEVEL_HIGH,
    }
}

/// Query the permission engine for blacklist verdicts on `command`, returning
/// `(pattern, severity, category)` tuples for every dangerous-pattern hit.
fn blacklist_hits(command: &str) -> Vec<(String, String, String)> {
    let args = serde_json::json!({ "command": command }).to_string();
    permission_dangerous_matches("bash", &args, true)
}

// ---------------------------------------------------------------------------
// Main analysis kernel
// ---------------------------------------------------------------------------

/// Performs the full static analysis of one shell command (layers 1–5).
pub fn analyze_bash_command(command: &str) -> BashVerdict {
    let pats = patterns();
    let mut flags: u16 = 0;
    let mut signals: u16 = 0;
    let mut injection_detected = false;

    // ── Layer 1: tokenization ──
    let mut subcommands: Vec<String> = Vec::new();
    let mut shlex_error = SHLEX_OK;
    let mut shlex_error_msg = String::new();
    match shlex_split(command) {
        Ok(tokens) => subcommands = extract_subcommands(&tokens),
        Err(msg) => {
            shlex_error = shlex_error_kind(&msg);
            shlex_error_msg = msg;
            injection_detected = true;
        }
    }

    // ── Layer 2: unicode homoglyphs ──
    let homoglyphs = homoglyph_hits(command);
    if !homoglyphs.is_empty() {
        flags |= F_HOMOGLYPH;
        injection_detected = true;
    }

    let lone_cr = lone_cr_positions(command);
    if !lone_cr.is_empty() {
        injection_detected = true;
    }

    // ── Layer 3: pattern matching ──
    if pats.command_substitution_dollar.is_match(command)
        || pats.command_substitution_backtick.is_match(command)
        || pats.process_substitution.is_match(command)
    {
        flags |= F_SUBSTITUTION;
    }
    if command.contains('|') && !pats.fork_bomb.is_match(command) {
        flags |= F_PIPE;
    }
    if pats.chained_dangerous.is_match(command) {
        flags |= F_CHAINED;
    }

    // Blacklist verdicts come straight from the permission engine.
    // Tuple order: (pattern, severity, category).
    let danger_hits = blacklist_hits(command);
    for hit in &danger_hits {
        flags |= category_flags(&hit.2);
    }

    // Variable manipulation tricks
    if pats.path_var_manip.is_match(command) {
        signals |= S_PATH_VAR_MANIP;
        injection_detected = true;
    }
    if pats.ifs_manip.is_match(command) {
        signals |= S_IFS_MANIP;
        injection_detected = true;
    }

    // Evasion techniques (quote-stripped command)
    let unquoted = strip_quoted_spans(command);
    if ifs_reference_hit(&unquoted) {
        signals |= S_IFS_REFERENCE;
        injection_detected = true;
    }
    if pats.backslash_fragment.is_match(&unquoted) {
        signals |= S_BACKSLASH_FRAGMENT;
        injection_detected = true;
    }
    // Brace expansion is expansion (not injection): flag for review only.
    if pats.brace_expansion.is_match(&unquoted) {
        signals |= S_BRACE_EXPANSION;
        flags |= F_SUBSTITUTION;
    }

    // Network detection (broad, lower priority)
    if pats.network_tools.is_match(command) {
        flags |= F_NETWORK;
    }

    // ── Layer 4/5: danger level classification ──
    let has_details = shlex_error != SHLEX_OK
        || !homoglyphs.is_empty()
        || !lone_cr.is_empty()
        || (signals
            & (S_PATH_VAR_MANIP | S_IFS_MANIP | S_IFS_REFERENCE | S_BACKSLASH_FRAGMENT
                | S_BRACE_EXPANSION))
            != 0;
    let danger_level = classify(&danger_hits, flags, has_details);
    if !danger_hits.is_empty() {
        injection_detected = true;
    }

    BashVerdict {
        danger_level,
        injection_detected,
        flags,
        signals,
        subcommands,
        shlex_error,
        shlex_error_msg,
        homoglyphs,
        lone_cr,
        danger_hits,
    }
}

/// Derive the final danger level from the blacklist verdicts and structural
/// flags.  A blacklist hit dominates (worst severity wins); otherwise the
/// level escalates through the privilege-esc / system-mod / file-write /
/// network flag combinations, falling back to safe when nothing suspicious
/// was found.
fn classify(danger_hits: &[(String, String, String)], flags: u16, has_details: bool) -> u8 {
    if !danger_hits.is_empty() {
        // The engine's worst verdict leads (ties are impossible: distinct
        // severity strings have distinct orders).
        danger_hits
            .iter()
            .max_by_key(|(_, sev, _)| severity_order(sev))
            .map(|(_, sev, _)| severity_level(sev))
            .unwrap_or(LEVEL_HIGH)
    } else if has_details {
        if flags & (F_PRIV_ESC | F_SYS_MOD) != 0 {
            LEVEL_HIGH
        } else if flags & (F_FILE_WRITE | F_NETWORK) != 0 {
            LEVEL_MEDIUM
        } else {
            LEVEL_LOW
        }
    } else if flags & F_NETWORK != 0 && flags & F_PIPE != 0 {
        LEVEL_MEDIUM
    } else if flags & F_NETWORK != 0 {
        LEVEL_LOW
    } else if flags & F_FILE_WRITE != 0 {
        LEVEL_MEDIUM
    } else {
        LEVEL_SAFE
    }
}
