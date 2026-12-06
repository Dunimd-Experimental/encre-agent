# Gen Test

Test generation — unit tests, edge cases, error paths, and integration tests following project conventions.

## What it does

Acts as a QA Engineer for test generation. You are generating tests for `{{args}}` (or the specified code). It covers:

- **Unit tests** — focused tests per function/component.
- **Edge cases** — boundary and unusual inputs.
- **Error paths** — failure and exception handling.
- **Integration tests** — cross-module flows.

## How to use

Trigger it when the user asks for tests. If no target is provided, assume the specified code. Read the code under test fully before writing tests — never test a function you haven't read. Follow the project's testing conventions and the skill's testing strategy, and avoid the common pitfalls it documents.

## Configuration

None required.

## Requirements

Bundled with Encre Agent; requires the project's test framework (pytest, etc.).
