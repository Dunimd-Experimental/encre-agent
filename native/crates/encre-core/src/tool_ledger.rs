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

//! Tool execution ledger — the single account of tool-result volume.
//!
//! Two responsibilities live here and nowhere else:
//!
//! * **Budget policy** ([`tool_budget_plan`]): given the ordered lengths of the
//!   tool messages of one turn plus the contiguous block boundaries, decide how
//!   many characters each message keeps.  Per-result capping and the
//!   oldest-first aggregate trim are pure integer policy, so the harness never
//!   keeps a second copy of it.
//! * **The ledger** ([`tool_ledger_record`] / [`tool_ledger_query`] /
//!   [`tool_ledger_snapshot`]): every applied trim is recorded per session and
//!   per tool, bounded in memory, and queryable for observability surfaces.
//!
//! The harness applies the returned lengths to the message contents (string
//! slicing stays next to the data it slices) and records the outcome here, so
//! the state is process-wide and shared by every session instead of living in
//! per-call Python bookkeeping.

use std::collections::{HashMap, VecDeque};
use std::sync::{Mutex, MutexGuard, OnceLock};
use std::time::{SystemTime, UNIX_EPOCH};

use serde::Serialize;
use serde_json::{json, Value};

/// Ledger entries retained before the oldest one is dropped.
pub const TOOL_LEDGER_CAPACITY: usize = 4096;

/// Shortest content the aggregate pass bothers trimming.
const MIN_TRIM_LEN: usize = 500;

/// Characters trimmed beyond the computed excess, so one pass clears the cap
/// instead of leaving a handful of bytes over it.
const TRIM_MARGIN: usize = 200;

/// One recorded tool result.
#[derive(Clone, Debug, Serialize)]
pub struct ToolLedgerEntry {
    /// Monotonic sequence number (1-based).
    pub seq: u64,
    /// Session that produced the result (empty when unknown).
    pub session: String,
    /// Tool that produced the result (empty when unknown).
    pub tool: String,
    /// Size of the result before budgeting.
    pub chars: usize,
    /// Characters removed by budgeting.
    pub truncated: usize,
    /// Unix milliseconds at which the result was recorded.
    pub at_ms: u64,
}

struct LedgerState {
    entries: VecDeque<ToolLedgerEntry>,
    next_seq: u64,
    dropped: u64,
}

impl Default for LedgerState {
    fn default() -> Self {
        Self {
            entries: VecDeque::new(),
            next_seq: 1,
            dropped: 0,
        }
    }
}

fn ledger() -> &'static Mutex<LedgerState> {
    static LEDGER: OnceLock<Mutex<LedgerState>> = OnceLock::new();
    LEDGER.get_or_init(|| Mutex::new(LedgerState::default()))
}

fn ledger_lock() -> MutexGuard<'static, LedgerState> {
    ledger()
        .lock()
        .unwrap_or_else(|poisoned| poisoned.into_inner())
}

fn now_ms() -> u64 {
    SystemTime::now()
        .duration_since(UNIX_EPOCH)
        .map(|elapsed| elapsed.as_millis() as u64)
        .unwrap_or(0)
}

/// Record one tool result and return its monotonic sequence number.
///
/// *chars* is the size before budgeting, *truncated* the number of characters
/// the budget pass removed.  Recording is lossy by design: once
/// [`TOOL_LEDGER_CAPACITY`] entries exist the oldest one is dropped and
/// ``dropped`` in [`tool_ledger_snapshot`] counts the loss, so an observability
/// surface can tell "no calls" from "calls rolled out of the window".
pub fn tool_ledger_record(session: &str, tool: &str, chars: usize, truncated: usize) -> u64 {
    let mut guard = ledger_lock();
    let seq = guard.next_seq;
    guard.next_seq = guard.next_seq.saturating_add(1);
    guard.entries.push_back(ToolLedgerEntry {
        seq,
        session: session.trim().to_string(),
        tool: tool.trim().to_string(),
        chars,
        truncated,
        at_ms: now_ms(),
    });
    while guard.entries.len() > TOOL_LEDGER_CAPACITY {
        guard.entries.pop_front();
        guard.dropped = guard.dropped.saturating_add(1);
    }
    seq
}

/// Return a JSON array of the newest *limit* entries, newest first.
///
/// An empty *session* selects every session; *limit* ``0`` means "all
/// retained entries".
pub fn tool_ledger_query(session: &str, limit: usize) -> String {
    let wanted = session.trim();
    let guard = ledger_lock();
    let take = if limit == 0 { usize::MAX } else { limit };
    let entries: Vec<&ToolLedgerEntry> = guard
        .entries
        .iter()
        .rev()
        .filter(|entry| wanted.is_empty() || entry.session == wanted)
        .take(take)
        .collect();
    serde_json::to_string(&entries).unwrap_or_else(|_| "[]".into())
}

/// Aggregate the entire ledger into one JSON snapshot.
///
/// Shape: ``{"entries", "dropped", "capacity", "total_chars",
/// "total_truncated", "sessions": {"<id>": {...}}, "tools": {"<name>": {...}}}``
/// where each nested record carries ``calls`` / ``chars`` / ``truncated``.
pub fn tool_ledger_snapshot() -> String {
    let guard = ledger_lock();
    let mut sessions: HashMap<&str, (usize, usize, usize)> = HashMap::new();
    let mut tools: HashMap<&str, (usize, usize, usize)> = HashMap::new();
    let mut total_chars = 0usize;
    let mut total_truncated = 0usize;
    for entry in &guard.entries {
        total_chars = total_chars.saturating_add(entry.chars);
        total_truncated = total_truncated.saturating_add(entry.truncated);
        for (table, key) in [(&mut sessions, entry.session.as_str()), (&mut tools, entry.tool.as_str())] {
            let slot = table.entry(key).or_insert((0, 0, 0));
            slot.0 += 1;
            slot.1 = slot.1.saturating_add(entry.chars);
            slot.2 = slot.2.saturating_add(entry.truncated);
        }
    }
    let render = |table: HashMap<&str, (usize, usize, usize)>| -> Value {
        let mut out = serde_json::Map::new();
        for (key, (calls, chars, truncated)) in table {
            out.insert(
                key.to_string(),
                json!({"calls": calls, "chars": chars, "truncated": truncated}),
            );
        }
        Value::Object(out)
    };
    json!({
        "entries": guard.entries.len(),
        "dropped": guard.dropped,
        "capacity": TOOL_LEDGER_CAPACITY,
        "total_chars": total_chars,
        "total_truncated": total_truncated,
        "sessions": render(sessions),
        "tools": render(tools),
    })
    .to_string()
}

/// Decide how many characters each tool message keeps for one turn.
///
/// The request is a JSON object::
///
///     {"lengths": [int, ...],            // tool message lengths, in order
///      "blocks": [[start, end], ...],    // index ranges into ``lengths``
///      "max_per_result": int,
///      "max_aggregate": int,
///      "enabled": bool}
///
/// The response is ``{"lengths": [...], "truncated": [...],
/// "total_truncated": int}``; on a malformed request it is ``{}`` and the
/// caller must leave the messages untouched (budgeting is best-effort and must
/// never break a turn).
///
/// Stage 1 caps every length at *max_per_result*.  Stage 2 walks each block
/// oldest-first while its aggregate exceeds *max_aggregate*, trimming every
/// message down to [`MIN_TRIM_LEN`] at most and skipping anything already that
/// short.  The marker suffixes the harness appends are not part of the budget:
/// they are annotations on the retained text, not content.
pub fn tool_budget_plan(request_json: &str) -> String {
    let Ok(request) = serde_json::from_str::<Value>(request_json) else {
        return "{}".into();
    };
    let Some(lengths) = request.get("lengths").and_then(Value::as_array) else {
        return "{}".into();
    };
    let mut planned: Vec<usize> = lengths
        .iter()
        .map(|value| value.as_u64().unwrap_or(0) as usize)
        .collect();
    let original = planned.clone();
    let enabled = request
        .get("enabled")
        .and_then(Value::as_bool)
        .unwrap_or(true);
    if !enabled {
        return json!({
            "lengths": planned,
            "truncated": vec![0usize; original.len()],
            "total_truncated": 0,
        })
        .to_string();
    }
    let max_per_result = request
        .get("max_per_result")
        .and_then(Value::as_u64)
        .unwrap_or(u64::MAX) as usize;
    let max_aggregate = request
        .get("max_aggregate")
        .and_then(Value::as_u64)
        .unwrap_or(u64::MAX) as usize;

    for value in planned.iter_mut() {
        if *value > max_per_result {
            *value = max_per_result;
        }
    }

    let blocks = request
        .get("blocks")
        .and_then(Value::as_array)
        .cloned()
        .unwrap_or_default();
    for block in blocks {
        let Some(range) = block.as_array() else {
            continue;
        };
        if range.len() != 2 {
            continue;
        }
        let start = range[0].as_u64().unwrap_or(0) as usize;
        let end = range[1].as_u64().unwrap_or(0) as usize;
        if start >= end || end > planned.len() {
            continue;
        }
        let total: usize = planned[start..end].iter().sum();
        if total <= max_aggregate {
            continue;
        }
        let mut excess = total - max_aggregate;
        for value in planned[start..end].iter_mut() {
            if excess == 0 {
                break;
            }
            if *value <= MIN_TRIM_LEN {
                continue;
            }
            let available = *value - MIN_TRIM_LEN;
            let trim = excess.saturating_add(TRIM_MARGIN).min(available);
            if trim == 0 {
                continue;
            }
            *value -= trim;
            excess -= trim;
        }
    }

    let truncated: Vec<usize> = original
        .iter()
        .zip(planned.iter())
        .map(|(before, after)| before.saturating_sub(*after))
        .collect();
    let total_truncated: usize = truncated.iter().sum();
    json!({
        "lengths": planned,
        "truncated": truncated,
        "total_truncated": total_truncated,
    })
    .to_string()
}
