# Task

Manages background sub-tasks through a unified task tool: create, list, get, output, stop, update.

## What it does

A single `task` tool using an `action` parameter to consolidate the entire task lifecycle:

- **create** — spawn a new background sub-task (bash, agent, or workflow), returning a task ID.
- **list** — enumerate all tasks with an optional status filter.
- **get** — one-shot snapshot of a single task's state (result truncated to 500 chars).
- **output** — stream task output with an optional blocking wait (result up to 5000 chars; `block=true` by default).
- **stop** — cancel a running task (idempotent; already-terminal tasks return friendly messages).
- **update** — low-level mutation of status/result/error.

## How to use

Use it for long-running work that would block the main conversation (builds, test suites, research delegations) and for parallelizable sub-problems to fan out to sub-agents. `create` returns the task ID needed for all other actions; `output` is the way to wait for and retrieve results (since `get` truncates the result field); prefer `stop` over `update` for cancellations. For short synchronous actions, just use the relevant tool directly; for the model's own task tracking, use the `todo` tool.

## Configuration

None required.

## Requirements

Bundled with Encre Agent; no extra setup.
