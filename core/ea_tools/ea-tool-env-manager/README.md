# Env Manager

Reads, writes, and loads environment variables and `.env` files so configuration can be inspected and adjusted safely.

## What it does

A single `env_manager` tool with two scopes:

- **process scope** — `get`, `set`, `delete`, `list` mutate the current process environment.
- **file scope** — `set`/`save` persist changes to a `.env` file.
- **load** — imports variables from `.env`, JSON, YAML, or TOML files into the process environment.
- **save** — exports the current environment to a file in env, JSON, or YAML format.

It handles multiple formats, preserves comments on file writes, and keeps config changes auditable — replacing bash `export`/`set`/`unset` and hand-editing `.env` files.

## How to use

The agent calls `env_manager` with `action`, `scope` (process/file), and the key/value as needed. Use `scope='file'` with `action='set'` to update a single key in an existing `.env` without rewriting unrelated lines. Avoid storing secrets in plain `.env` files committed to version control — prefer environment variables or a secrets manager.

## Configuration

Optional dependency: `python-dotenv>=1`.

## Requirements

Bundled with Encre Agent; `python-dotenv` is installed on demand for `.env` parsing.
