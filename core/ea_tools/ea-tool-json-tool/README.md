# JSON Tool

Validates, formats, minifies, queries, and transforms JSON documents with a small expression language.

## What it does

A JSON utility tool with six actions, accepting input either as an inline `data` string or via `file_path`:

- **validate** — check JSON well-formedness.
- **format** — pretty-print (and rewrites the file in place when given `file_path`).
- **minify** — remove whitespace (and rewrites the file).
- **transform** — render a dict as `key:value` lines or a list as newline-delimited JSON.
- **schema** — infer a JSON-Schema-style type tree.
- **query** — resolve a dot-notation path (e.g. `data.items[0].name`).

It returns structured output rather than piping through `jq`/python in bash, and it supports JSON-Schema-style type inference.

## How to use

Call `json_tool` with an `action` and either `data` or `file_path`. For `format`/`minify` on a file the file is rewritten in place — pass `data` instead to get the result without touching the file. Avoid querying huge JSON with deep paths; extract the slice you need first.

## Configuration

None required.

## Requirements

Bundled with Encre Agent; no extra setup.
