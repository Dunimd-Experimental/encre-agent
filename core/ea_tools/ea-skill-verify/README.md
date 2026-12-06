# Verify

Runs a code verification pipeline — static analysis, tests, and build — before considering work done.

## What it does

A four-step verification pipeline that checks code before it is declared complete:

1. **Identify targets** — default to all modified files (from git) when no explicit target is given.
2. **Static analysis** — syntax/import checks, type checking, and linting.
3. **Unit + integration tests** — discover, execute, and analyze the test suite.
4. **Build verification** — build the project and run a smoke test.

## How to use

Trigger it before finishing any code change to confirm it is correct and doesn't break the build. Run the steps in order and do not skip any — each catches a different class of failure. Present the results so the user knows exactly what passed and what failed.

## Configuration

None required; uses the project's existing toolchain (linter, type checker, test runner, build system).

## Requirements

Bundled with Encre Agent; requires the project's own lint/test/build tooling.
