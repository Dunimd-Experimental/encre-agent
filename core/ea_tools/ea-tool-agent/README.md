# Agent

Spawns one or more sub-agents to work on independent sub-tasks in parallel, each running as a full autonomous session with its own tool budget and returning an aggregated result.

## What it does

A single `agent` tool with four execution modes: `sync` (wait for results), `async` (fire and continue), `background` (detached), and `isolated` (sandboxed). Each sub-agent runs as a complete autonomous session and returns an aggregated result.

- **Fan-out:** pass a `tasks` array to run sub-agents concurrently, capped at 4 in flight.
- **Capability scoping:** pick a built-in `agent_name` — `Explore` (read-only) or `Plan` (no writes) — to constrain what each sub-agent can do.
- **Aggregation:** results from all sub-agents are combined into one return value for the caller.

## How to use

Use it when a goal splits into independent workstreams (e.g. research X while coding Y), when you want to fan out exploration across multiple angles, or when a long sub-task would otherwise block the main thread. Each prompt is the complete instruction — be specific about inputs, expected output, and constraints.

**Not for:** a single linear task (do it inline), a sequenced pipeline with dependencies (use the `workflow` tool), or role-specialised multi-agent review (use `workflow` in `team` mode).

**Pitfalls:** sub-agents cannot spawn further sub-agents (single level of delegation only); concurrency is per-call, not global. All prompts passed to sub-agents **must be written in English** — sub-agents think, reason, and respond in English for reliable state matching and output parsing.

## Configuration

None required.

## Requirements

Bundled with Encre Agent; no extra setup.
