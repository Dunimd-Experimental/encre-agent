# Web Fetch

Fetches a single URL and returns its content as plain text, markdown, or raw HTML.

## What it does

A `web_fetch` tool with `text` / `markdown` / `html` actions. It uses the Exa crawler (with JS rendering) as the primary path and an SSRF-guarded `httpx` client as the fallback. This tool lives in the deferred plugin zone — the native base only carries the primitives every agent needs offline (terminal, file read/write/edit, web search), and this one is discovered via `manage(discover)`.

## How to use

Use it after `web_search` finds a URL, or for known URLs you want to read as text/markdown. Choose the format that fits the task: `markdown` for prose articles, `text` for raw extraction, `html` when you need the underlying markup.

## Configuration

Optional dependency group: `httpx>=0.27`, `markdownify`, `beautifulsoup4`, `lxml`.

## Requirements

Bundled with Encre Agent; `httpx` and the parsing helpers are installed on demand.
