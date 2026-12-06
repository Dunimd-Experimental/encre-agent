# REST Client

Issues an HTTP request against an arbitrary REST or GraphQL endpoint using `httpx` and returns the status code, headers, and parsed body — the model-facing equivalent of `curl`.

## What it does

A single `rest_client` tool with `GET` / `POST` / `PUT` / `DELETE` / `PATCH` methods. Any endpoint the user can reach from the shell can be reached from here. The response body is truncated at 50K characters (with a `... (truncated to 50K chars)` marker) so a naive `GET /all` against a large public API cannot overwhelm the model's context window or the tool-result transcript.

## How to use

Call it to reach a documented REST/GraphQL API by URL, integrate with a third-party service, or fetch a JSON resource that is not a human-readable web page. Pass the body as a JSON string for JSON APIs and set the `Content-Type` header accordingly; JSON responses are auto-parsed into a structured `{status, headers, body}` object. Prefer `web_fetch` for web pages (renders JS, strips boilerplate) and the `browser` tool for clicks/form-fills/logins. Non-GET methods are flagged destructive — confirm the user actually wants the side effect.

## Configuration

Optional dependency: `requests>=2.31` (or the underlying `httpx`).

## Requirements

Bundled with Encre Agent; no extra setup beyond `httpx`.
