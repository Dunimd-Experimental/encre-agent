# Glob

Fast file pattern matching using glob patterns.

## What it does

A single `glob` tool that matches file paths against glob patterns (e.g. `*.ts`, `src/**/*.tsx`) and returns the matches sorted alphabetically. It skips hidden directories and common tooling directories, and respects sandbox rules. It is faster than `ls`/`find` in bash for file discovery and returns a clean, token-efficient list.

## How to use

The agent calls `glob` with a `pattern` (and optional `path` to scope to a subdirectory before grepping — the smaller the search root, the faster everything runs). Use `**` to recurse. Avoid overly broad patterns like `**/*` on huge monorepos, which return thousands of paths and waste tokens.

## Configuration

None required.

## Requirements

Bundled with Encre Agent; stdlib `glob`, no extra dependencies.
