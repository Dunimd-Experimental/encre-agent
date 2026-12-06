# Info

Rich-card visualization tool that renders self-contained HTML/CSS/JS inside a sandboxed iframe, or a native media gallery for images/videos.

## What it does

A single `info` tool with three display modes:

- **base** (default) — render the HTML document as a rich card in the chat timeline.
- **code** — show the raw source without rendering.
- **split** — split layout.

The payload is treated as opaque content and passed to the frontend, which sandboxes it in an iframe for safety. To display images or videos natively, pass a `media` array with `{type, src}` objects.

## How to use

The agent calls `info` with `display` and the `html` payload (or `media` array). A complete document including `<html>`, `<head>`, `<body>` and all required CSS is strongly preferred — fragments or a bare `<style>` block still render but may look broken. Keep content self-contained (inline CSS/JS, no external fetches); external scripts may be blocked by the sandbox.

## Configuration

None required.

## Requirements

Bundled with Encre Agent; no extra dependencies (the frontend sandboxes the payload).
