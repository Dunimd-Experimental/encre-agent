"""Characterization tests for MCP transport pure helpers.

Locks the CURRENT behavior of `_strip_surrounding_quotes` and the MCP
exception hierarchy in `tools/_mcp_transport.py`.
"""
from __future__ import annotations

from encre.tools._mcp_transport import (
    MCPError,
    MCPProtocolError,
    MCPTransportError,
    _strip_surrounding_quotes,
)


def test_strip_matching_double_quotes():
    assert _strip_surrounding_quotes('"hello"') == "hello"


def test_strip_matching_single_quotes():
    assert _strip_surrounding_quotes("'hello'") == "hello"


def test_strip_no_quotes_returns_unchanged():
    assert _strip_surrounding_quotes("hello") == "hello"


def test_strip_unmatched_quote_returns_unchanged():
    assert _strip_surrounding_quotes('"hello') == '"hello'


def test_strip_empty_quoted_returns_empty():
    assert _strip_surrounding_quotes('""') == ""


def test_strip_only_strips_one_pair():
    assert _strip_surrounding_quotes('""hello""') == '"hello"'


def test_mcp_transport_error_is_mcp_error():
    assert issubclass(MCPTransportError, MCPError)


def test_mcp_protocol_error_is_mcp_error():
    assert issubclass(MCPProtocolError, MCPError)


def test_mcp_protocol_error_fields():
    err = MCPProtocolError(-32601, "Method not found", {"detail": "x"})
    assert err.code == -32601
    assert err.message == "Method not found"
    assert err.data == {"detail": "x"}
    assert str(err) == "[-32601] Method not found"


def test_mcp_protocol_error_data_defaults_none():
    err = MCPProtocolError(1, "boom")
    assert err.data is None
