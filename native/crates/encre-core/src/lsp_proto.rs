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

//! Minimal Language Server Protocol (LSP) message parsing and construction.
//!
//! Covers just enough of JSON-RPC 2.0 and the `textDocument/publishDiagnostics`
//! notification for the harness to drive a language server over stdio: it
//! parses inbound messages into typed [`LspMessage`] / [`LspDiagnostic`]
//! values and builds outbound requests, notifications, and the framing
//! `Content-Length` header the protocol requires.
use serde::{Deserialize, Serialize};

// ---------------------------------------------------------------------------
// LSP domain types — the subset of the protocol the harness consumes
// ---------------------------------------------------------------------------

/// A zero-based position in a text document.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
pub struct LspPosition {
    /// Zero-based line index.
    pub line: u32,
    /// Zero-based UTF-16 code-unit offset on the line.
    pub character: u32,
}

/// A range between two positions in a text document.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
pub struct LspRange {
    /// Inclusive start position.
    pub start: LspPosition,
    /// Exclusive end position.
    pub end: LspPosition,
}

/// A diagnostic reported by a language server.
#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub struct LspDiagnostic {
    /// The range at which the diagnostic applies.
    pub range: LspRange,
    /// Severity: 1 = Error, 2 = Warning, 3 = Information, 4 = Hint.
    #[serde(default)]
    pub severity: u8,
    /// Human-readable diagnostic message.
    #[serde(default)]
    pub message: String,
    /// Source of the diagnostic (e.g. "rustc", "pyright").
    #[serde(default)]
    pub source: String,
}

/// A generic JSON-RPC 2.0 message — either a request or a notification.
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct LspMessage {
    /// Protocol version; must be `"2.0"`.
    #[serde(default = "default_jsonrpc")]
    pub jsonrpc: String,
    /// Correlation ID for requests; `None` for notifications.
    #[serde(default)]
    pub id: Option<u64>,
    /// Method name, e.g. `"textDocument/publishDiagnostics"`.
    #[serde(default)]
    pub method: String,
    /// Method parameters as raw, unparsed JSON.
    #[serde(default)]
    pub params: serde_json::Value,
}

/// Default `"jsonrpc"` field value applied when an inbound message omits it.
fn default_jsonrpc() -> String {
    "2.0".to_string()
}

/// Typed shape of a `textDocument/publishDiagnostics` `params` object.
#[derive(Deserialize)]
struct PublishDiagnosticsParams {
    /// Document URI the diagnostics refer to; unused here beyond deserialization.
    #[allow(dead_code)]
    uri: String,
    /// Diagnostics reported for that document.
    diagnostics: Vec<LspDiagnostic>,
}

// ---------------------------------------------------------------------------
// Parsing — raw JSON-RPC text into typed messages
// ---------------------------------------------------------------------------

/// Parse a raw JSON-RPC message string into an [`LspMessage`].
///
/// The input must be the JSON body of a valid JSON-RPC 2.0 request or
/// notification — any `Content-Length` framing header must already be stripped
/// by the caller.
///
/// # Errors
///
/// Returns an error if `raw` is not well-formed JSON or does not match the
/// [`LspMessage`] shape.
pub fn parse_lsp_message(raw: &str) -> Result<LspMessage, String> {
    serde_json::from_str::<LspMessage>(raw)
        .map_err(|e| format!("Failed to parse LSP message: {}", e))
}

/// Extract the diagnostics from a `textDocument/publishDiagnostics` payload.
///
/// `raw` must be the notification's **params** object — the value of the
/// `params` field in the JSON-RPC envelope, not the envelope itself.
///
/// # Errors
///
/// Returns an error if `raw` does not deserialize into the expected
/// publish-diagnostics shape.
pub fn parse_diagnostics(raw: &str) -> Result<Vec<LspDiagnostic>, String> {
    let params: PublishDiagnosticsParams = serde_json::from_str(raw)
        .map_err(|e| format!("Failed to parse publishDiagnostics params: {}", e))?;
    Ok(params.diagnostics)
}

// ---------------------------------------------------------------------------
// Construction — typed messages into transmission-ready strings
// ---------------------------------------------------------------------------

/// Build a JSON-RPC 2.0 request string with the given `id`, `method`, and `params`.
///
/// The result is compact JSON (no extra whitespace), ready to write to an LSP
/// server's stdin. The caller must frame it with a
/// [`build_content_length_header`] header when using the stdio transport.
///
/// If serialization unexpectedly fails, a minimal `{"jsonrpc":"2.0"}` stub is
/// returned so the message is still well-formed.
pub fn build_lsp_request(id: u64, method: &str, params: serde_json::Value) -> String {
    let msg = serde_json::json!({
        "jsonrpc": "2.0",
        "id": id,
        "method": method,
        "params": params,
    });
    // Compact representation: no extra whitespace
    serde_json::to_string(&msg).unwrap_or_else(|_| r#"{"jsonrpc":"2.0"}"#.to_string())
}

/// Build a JSON-RPC 2.0 notification string — a request with no `id` field.
///
/// Like [`build_lsp_request`], the result is compact JSON that the caller must
/// frame with a `Content-Length` header for the stdio transport. Because there
/// is no `id`, the server sends no response.
///
/// If serialization unexpectedly fails, a minimal `{"jsonrpc":"2.0"}` stub is
/// returned so the message is still well-formed.
pub fn build_lsp_notification(method: &str, params: serde_json::Value) -> String {
    let msg = serde_json::json!({
        "jsonrpc": "2.0",
        "method": method,
        "params": params,
    });
    serde_json::to_string(&msg).unwrap_or_else(|_| r#"{"jsonrpc":"2.0"}"#.to_string())
}

/// Build the LSP `Content-Length` header for a JSON message body.
///
/// The returned string is `Content-Length: <N>\r\n\r\n`, where `<N>` is the
/// byte length of `content`; the caller writes it immediately before `content`
/// to frame a single stdio message.
///
/// Note the count is in bytes (`str::len`), which is what the protocol
/// requires and what may differ from the character count for non-ASCII bodies.
pub fn build_content_length_header(content: &str) -> String {
    format!("Content-Length: {}\r\n\r\n", content.len())
}

/// Assemble a complete, transmission-ready LSP message from a JSON body.
///
/// Convenience that prepends the [`build_content_length_header`] framing for
/// `body` and returns header + body as one string ready for the server's stdin.
pub fn build_lsp_message(body: &str) -> String {
    format!("{}{}", build_content_length_header(body), body)
}

// ---------------------------------------------------------------------------
// Tests
// ---------------------------------------------------------------------------

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_parse_lsp_message() {
        let raw = r#"{"jsonrpc":"2.0","id":1,"method":"initialize","params":{}}"#;
        let msg = parse_lsp_message(raw).unwrap();
        assert_eq!(msg.jsonrpc, "2.0");
        assert_eq!(msg.id, Some(1));
        assert_eq!(msg.method, "initialize");
    }

    #[test]
    fn test_parse_notification() {
        let raw = r#"{"jsonrpc":"2.0","method":"exit","params":null}"#;
        let msg = parse_lsp_message(raw).unwrap();
        assert!(msg.id.is_none());
        assert_eq!(msg.method, "exit");
    }

    #[test]
    fn test_parse_diagnostics() {
        let raw = r#"{
            "uri": "file:///test.py",
            "diagnostics": [
                {
                    "range": {
                        "start": {"line": 1, "character": 0},
                        "end": {"line": 1, "character": 10}
                    },
                    "severity": 1,
                    "message": "Syntax error",
                    "source": "pyright"
                }
            ]
        }"#;
        let diags = parse_diagnostics(raw).unwrap();
        assert_eq!(diags.len(), 1);
        assert_eq!(diags[0].severity, 1);
        assert_eq!(diags[0].message, "Syntax error");
        assert_eq!(diags[0].source, "pyright");
        assert_eq!(diags[0].range.start.line, 1);
    }

    #[test]
    fn test_build_lsp_request() {
        let req = build_lsp_request(42, "textDocument/completion", serde_json::json!({}));
        assert!(req.contains("42"));
        assert!(req.contains("textDocument/completion"));
        assert!(req.starts_with('{'));
    }

    #[test]
    fn test_content_length_header() {
        let header = build_content_length_header("hello");
        assert_eq!(header, "Content-Length: 5\r\n\r\n");
    }

    #[test]
    fn test_build_lsp_message() {
        let body = r#"{"jsonrpc":"2.0","method":"test"}"#;
        let msg = build_lsp_message(body);
        assert!(msg.starts_with("Content-Length:"));
        assert!(msg.ends_with(body));
    }
}
