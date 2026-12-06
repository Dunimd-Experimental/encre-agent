# Test Runner

Runs the project's test suite — pytest, vitest, jest, or cargo test — and returns a structured JSON report.

## What it does

A real test-runner tool that is intentionally framework-aware. It inspects the workspace to pick the right test runner, invokes it as a real subprocess, and parses the resulting report into a structured JSON document the agent can consume (and the desktop UI renders as a red/green test panel). Actions: `pytest`, `vitest`, `jest`, `cargo`.

## How to use

Use it instead of invoking the test runner directly via bash — it auto-detects the framework from project files and parses results into per-test status (passed/failed/skipped), failure messages, timing, and a summary. This gives the agent a reliable, machine-readable signal for whether a change is safe.

## Configuration

None required; the runner is selected automatically from the workspace.

## Requirements

Bundled with Encre Agent; requires the target runner (`pytest`, `vitest`, `jest`, or `cargo`) to be installed in the project.
