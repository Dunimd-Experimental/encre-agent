# Lint & Format

A code checker and tidier. It finds problems in code (like spelling mistakes, but for programming) and can automatically clean up formatting.

## What it does

The agent can check the code it just wrote before handing it back to you:

- **Check** — scans the code and reports what's wrong and where (which file, which line). Nothing is changed.
- **Fix** — automatically corrects the problems that have a safe, known solution.
- **Format** — tidies the code's appearance (spacing, line breaks) so the whole project looks consistent.

It knows which language it's looking at and picks the right real-world tool on its own: **ruff** for Python, **eslint + prettier** for JavaScript/TypeScript, **cargo fmt + clippy** for Rust. The results come back as a clear list — severity, rule, file, line — that shows up as yellow/red highlights in the app.

## How it's used

Usually automatic: after the agent finishes editing code it runs a check and fixes what it can before telling you "done". You can also ask directly: "检查一下刚才改的文件有没有问题" or "format the harness folder".

## Permissions

- **Read files** — to scan your project's source code.
- **Write files** — only when fixing or formatting, which rewrite files in place.
- **Run programs** — the real checker tools (ruff, eslint, cargo) are started as separate programs on your machine.

## Requirements

The checker for your language must be installed and available in the system PATH (`ruff`, `eslint`, or the Rust toolchain). Nothing is bundled.
