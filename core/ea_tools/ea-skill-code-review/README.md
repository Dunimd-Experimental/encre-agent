# Code Review

Performs expert code audits across correctness, security, performance, maintainability, and codebase fit.

## What it does

A structured review methodology. It always **reads the code before reviewing** — never review unread code. When reviewing changes, it looks at `git diff` (or `git diff --staged`) first. Findings are graded **P0–P4**, and the grade decides whether the change merges:

- **P0 / P1** — must fix before merge (correctness, security, or severe performance).
- **P2 / P3** — should fix or consider, but not blocking.
- **P4** — nit / optional improvement.

It applies a multi-language quality checklist (Python, TypeScript, Go, etc.) and covers performance, security, maintainability, and fit with the existing codebase.

## How to use

Trigger on a code-review request. Read the code in full, review the diff first for changes, then grade each finding P0–P4 and report whether the change is ready to merge.

## Configuration

None required.

## Requirements

Bundled with Encre Agent; no extra setup.
