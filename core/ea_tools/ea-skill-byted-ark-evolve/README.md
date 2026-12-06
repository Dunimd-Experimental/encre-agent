# Byted Ark Evolve

Guides agent self-evolution: the unit of change is the whole Agent Identity + Context + Protocol + Capability + Runtime.

## What it does

A self-evolution skill that treats the agent's entire identity/runtime as one evolvable unit. Core principles:

- **Priorities** — Quality > Reliability > Efficiency > Cost.
- **Pareto constraint** — a proposed change that degrades a higher-priority dimension is blocked and the user is asked.
- **Immediate effect** — a write takes effect immediately and loads in the next session.
- **Align-before-execute** — proposals are aligned with the user before executing.

It supports `/evolve init`, a sequential first-install flow, and direct tracking of user-made changes. Reference files are read on demand rather than loaded with the session.

## How to use

Trigger it when the user wants the agent to improve itself. Init the evolve flow, let it propose changes, confirm the Pareto constraint, and apply aligned proposals.

## Configuration

None required.

## Requirements

Bundled with Encre Agent; no extra setup.
