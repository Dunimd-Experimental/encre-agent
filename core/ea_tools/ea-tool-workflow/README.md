# Workflow

Orchestrates a complex, multi-step goal as a coordinated multi-agent workflow.

## What it does

A single `workflow` tool with `light` / `team` modes. It decomposes the goal into a DAG of sub-tasks and executes them as sub-agent runs with dependency-aware parallelism, retries, and live progress streaming. Two modes:

- **light** (default) — runs each task as a plain capable sub-agent with dependency-output injection.
- **team** — additionally assigns specialised roles (architect / coder / reviewer / ...) so the sub-tasks are executed by role-specialised agents.

## How to use

Use it for a complex, multi-step goal that benefits from decomposition and parallel sub-agents rather than a single linear pass. Define the sub-tasks and their dependencies; the tool schedules them respecting the DAG, streams progress, and returns the aggregated result.

## Configuration

None required.

## Requirements

Bundled with Encre Agent; no extra setup.
