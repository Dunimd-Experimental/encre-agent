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

//! Batched token accounting for chat message lists.
//!
//! Mirrors the Python `count_message_tokens` walk (content strings, content
//! blocks, tool calls, a flat per-payload image charge, and per-message
//! overhead) using the compiled tokenizer, so the whole traversal runs
//! natively instead of re-entering Python for every text segment.

use std::sync::OnceLock;

use regex::{Captures, Regex};
use serde_json::Value;

use crate::tokenizer::count_tokens;

const PAYLOAD_MARKER: &str = "[binary payload]";
const PAYLOAD_IMAGE_TOKENS: usize = 170;
const PER_MESSAGE_OVERHEAD: usize = 8;

fn data_url_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| {
        Regex::new(r"data:[a-zA-Z0-9.+-]+/[a-zA-Z0-9.+-]+;base64,[A-Za-z0-9+/=\s]+")
            .expect("static pattern")
    })
}

fn base64_run_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"[A-Za-z0-9+/]{1024,}={0,2}").expect("static pattern"))
}

/// Replace inline binary payloads (data URLs and long base64 runs) with a
/// marker; returns `(text, payload_count)`.
///
/// Both patterns are linear scans. Long base64 runs (>=1024 chars) are
/// payload-scale and never legitimate prose, so the false-positive risk is
/// negligible, while missing a payload would badly under-count context size.
pub fn strip_binary_payloads(text: &str) -> (String, usize) {
    let mut count = 0usize;
    let after_urls = data_url_re().replace_all(text, |_: &Captures| {
        count += 1;
        PAYLOAD_MARKER.to_string()
    });
    let after_runs = base64_run_re().replace_all(&after_urls, |_: &Captures| {
        count += 1;
        PAYLOAD_MARKER.to_string()
    });
    (after_runs.into_owned(), count)
}

/// Python truthiness for the JSON values that gate the image-tile charge.
fn json_truthy(v: &Value) -> bool {
    match v {
        Value::Null => false,
        Value::Bool(b) => *b,
        Value::Number(n) => n.as_f64().map_or(false, |f| f != 0.0),
        Value::String(s) => !s.is_empty(),
        Value::Array(a) => !a.is_empty(),
        Value::Object(o) => !o.is_empty(),
    }
}

/// Estimate the total token count for a JSON-serialised chat message list.
///
/// Walks content strings, list-based content blocks, and tool calls, summing
/// token estimates for each piece of text. Non-string tool-call arguments and
/// non-string block texts count as zero rather than erroring; empty-value
/// `image_url`/`source` fields follow Python truthiness when deciding whether
/// to charge for an image tile.
pub fn count_message_tokens(messages_json: &str) -> usize {
    let Ok(Value::Array(messages)) = serde_json::from_str::<Value>(messages_json) else {
        return 0;
    };
    let mut total = 0usize;
    for msg in &messages {
        match msg.get("content") {
            Some(Value::String(content)) => {
                let (stripped, payloads) = strip_binary_payloads(content);
                total += count_tokens(&stripped) + payloads * PAYLOAD_IMAGE_TOKENS;
            }
            Some(Value::Array(blocks)) => {
                // Multi-part content blocks (vision / tool results, etc.).
                for block in blocks {
                    let Some(block) = block.as_object() else { continue };
                    let text = block.get("text").and_then(|v| v.as_str());
                    match text {
                        Some(t) if !t.is_empty() => {
                            let (stripped, payloads) = strip_binary_payloads(t);
                            total += count_tokens(&stripped) + payloads * PAYLOAD_IMAGE_TOKENS;
                        }
                        // Vision / document blocks carry no text but still
                        // consume tokens (image tiles + caption).  ~170 per
                        // tile is a close OpenAI/Anthropic approximation.
                        _ => {
                            let has_media = block.get("image_url").map_or(false, json_truthy)
                                || block.get("source").map_or(false, json_truthy)
                                || block
                                    .get("type")
                                    .and_then(|v| v.as_str())
                                    .map_or(false, |t| {
                                        matches!(t, "image" | "image_url" | "document" | "file")
                                    });
                            if has_media {
                                total += PAYLOAD_IMAGE_TOKENS;
                            }
                        }
                    }
                }
            }
            _ => {}
        }
        // Account for the serialised tool name and arguments.
        if let Some(Value::Array(tool_calls)) = msg.get("tool_calls") {
            if !tool_calls.is_empty() {
                for tc in tool_calls {
                    let Some(tc) = tc.as_object() else { continue };
                    let name = tc.get("name").and_then(|v| v.as_str()).unwrap_or("");
                    total += count_tokens(name);
                    if let Some(Value::String(args)) = tc.get("arguments") {
                        if !args.is_empty() {
                            let (stripped, payloads) = strip_binary_payloads(args);
                            total += count_tokens(&stripped) + payloads * PAYLOAD_IMAGE_TOKENS;
                        }
                    }
                }
            }
        }
        // Per-message overhead (role, formatting tokens).
        total += PER_MESSAGE_OVERHEAD;
    }
    total
}
