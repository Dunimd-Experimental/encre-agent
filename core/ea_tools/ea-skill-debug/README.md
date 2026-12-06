# Debug

Provides a systematic debugging workflow: gather logs, analyze the root cause, isolate, fix, and verify errors.

## What it does

The skill structures a bug fix into four phases instead of guesswork:

1. **Information Gathering** — collect error logs, environment details, and git state; if no specific target is given, assume the current project.
2. **Root Cause Analysis** — reason about the actual cause, not the symptom.
3. **Reproduction and Isolation** — reproduce deterministically and narrow the culprit.
4. **Fix and Verify** — apply the fix and confirm against a clear pass/fail check.

If the root cause can't be determined, the skill has you explain what additional information you need and what you have already ruled out, rather than guessing. It pairs naturally with other tools (e.g. logs, test runners) and documents the common pitfalls that lead debuggers astray.

## How to use

Trigger it when an error, crash, failing test, or unexpected behavior needs diagnosis. Follow the four phases in order and capture the reproduction, diagnosis, and verification in the output so the result is auditable.

## Configuration

None required.

## Requirements

Bundled with Encre Agent; no extra setup.
