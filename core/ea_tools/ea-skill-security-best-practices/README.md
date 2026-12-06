# Security Best Practices

Language- and framework-specific security best-practice reviews with actionable improvements.

## What it does

Identifies the languages and frameworks in the current context, then loads the relevant references about security best practices. The loaded information is used to:

- **Write secure-by-default code** — apply the referenced practices to new code.
- **Passively detect** major issues in existing code.
- **Provide a vulnerability report** (if requested) and suggest fixes.

It identifies ALL languages and ALL frameworks in scope (frontend and backend, focusing on primary core frameworks). Report format and fixes follow the skill's `Report Format` / `Fixes` sections; general advice covers topics like avoiding incrementing IDs for public resource IDs and TLS.

## How to use

Trigger **only** when the user explicitly requests security best-practices guidance, a security review/report, or secure-by-default coding help. Trigger only for supported languages (python, javascript/typescript, go). Do **not** trigger for general code review, debugging, or non-security tasks.

## Configuration

None required.

## Requirements

Bundled with Encre Agent; supports Python, JavaScript/TypeScript, and Go.
