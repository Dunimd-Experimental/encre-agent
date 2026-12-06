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

//! Ledger JSONL scanning for the Encre Agent Harness event backbone.
//!
//! Parses decrypted JSONL ledger lines and filters the resulting records by
//! an optional session id and an optional event-type set. The strict parser
//! rejects a few JSON extensions Python's `json.loads` accepts (for example
//! `NaN` / `Infinity` constants and big integers), so lines the parser
//! rejects are reported back by index and the Python replay path re-parses
//! them with its own exact tolerance.

use serde_json::Value;
use std::collections::HashSet;

/// Scan JSONL `lines` and parse + filter the records.
///
/// Returns `(records, failed)` where `records` is aligned with `lines`:
/// `Some(record)` for every line that parsed into a JSON object and matched
/// the filters, `None` otherwise. `failed` lists the indices of lines the
/// strict parser rejected; the caller may re-parse those with a more
/// tolerant parser without affecting the result order.
///
/// The filters are deliberately conservative: a record is only dropped when
/// the Python-side `str(...)` conversion is known to produce a non-matching
/// value, so the Python replay loop (which re-checks both filters on the
/// converted fields) always agrees with the pre-filter.
///
/// # Arguments
///
/// * `lines` - Decrypted JSONL line texts, in file order.
/// * `session_id` - When `Some`, keep records whose `session_id` field is a
///   JSON string equal to it (a missing field only matches an empty string).
/// * `event_types` - When `Some`, keep records whose `kind` field is a JSON
///   string contained in the set.
pub fn scan_lines(
    lines: &[String],
    session_id: Option<&str>,
    event_types: Option<&[String]>,
) -> (Vec<Option<Value>>, Vec<usize>) {
    let types: Option<HashSet<&str>> =
        event_types.map(|set| set.iter().map(String::as_str).collect());
    let mut records: Vec<Option<Value>> = Vec::with_capacity(lines.len());
    let mut failed: Vec<usize> = Vec::new();
    for (idx, line) in lines.iter().enumerate() {
        match serde_json::from_str::<Value>(line) {
            // A rejected line still occupies its slot in `records` so the
            // result stays aligned with `lines` (as documented).
            Err(_) => {
                failed.push(idx);
                records.push(None);
            }
            Ok(value) => {
                let keep = value
                    .as_object()
                    .map_or(false, |obj| {
                        session_matches(obj, session_id) && kind_matches(obj, types.as_ref())
                    });
                records.push(if keep { Some(value) } else { None });
            }
        }
    }
    (records, failed)
}

/// Conservative session filter over a record object.
///
/// Only a JSON-string `session_id` that differs from the query (or a missing
/// field when the query is non-empty) is rejected; non-string fields are
/// kept because Python's `str()` conversion of them is not replicated here.
fn session_matches(obj: &serde_json::Map<String, Value>, session_id: Option<&str>) -> bool {
    match session_id {
        None => true,
        Some(query) => match obj.get("session_id") {
            None => query.is_empty(),
            Some(Value::String(s)) => s == query,
            Some(_) => true,
        },
    }
}

/// Conservative event-type filter over a record object.
///
/// Mirrors [`session_matches`]: only a JSON-string `kind` outside the set
/// (or a missing field when the empty string is not in the set) is rejected.
fn kind_matches(obj: &serde_json::Map<String, Value>, types: Option<&HashSet<&str>>) -> bool {
    match types {
        None => true,
        Some(set) => match obj.get("kind") {
            None => set.contains(""),
            Some(Value::String(s)) => set.contains(s.as_str()),
            Some(_) => true,
        },
    }
}
