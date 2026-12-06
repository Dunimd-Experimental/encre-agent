# Grep

High-fidelity content search that uses ripgrep when available, with a Rust-native fallback covering the same flag set.

## What it does

A single `grep` tool with three actions:

- **content** — return matching lines with line numbers.
- **files_with_matches** — list only the files containing matches.
- **count** — count matches per file.

The flags mirror the ripgrep CLI, so familiar semantics apply regardless of which backend runs. It returns structured output instead of raw bash `grep`/`rg` output.

## How to use

The agent calls `grep` with `pattern`, `action`, and an optional `path`. Use it instead of bash `grep`/`rg` for reliable, structured searches across the workspace.

## Configuration

None required; ripgrep is used automatically when present, otherwise the Rust-native fallback runs.

## Requirements

Bundled with Encre Agent; no extra dependencies (ripgrep optional, fallback built in).
