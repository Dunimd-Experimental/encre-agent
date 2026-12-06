# Skill

Activates a domain skill or a tool usage guide by name so its detailed guidance is injected into the next turn's system prompt.

## What it does

A single `skill` tool that lets the model activate a skill itself, closing the loop between the auto-discovered skill catalogue and the model's own decision — without requiring the user to type `/skill-name`. Two kinds are addressed:

- **Domain skills** (e.g. `travel-flights`, `pdf`, `data-viz`) — add expertise for a request that matches the skill's purpose.
- **Tool usage guides** named `tool-<tool>` (e.g. `tool-glob`) — document a tool's exact parameters, best practices, and pitfalls.

The activated guidance is injected into the next turn's system prompt, the same channel used by auto-activated document skills.

## How to use

Load a tool guide before the first call to that tool whenever its arguments are not obvious from the schema; load a domain skill when the user's request matches its purpose. Exact names are listed in the system prompt's Tool Usage Guides and Skills sections; `name=\`` enumerates everything. Pass relevant request context via `args`. An unknown name returns an error — verify spelling against the catalogue; activating an already-loaded guide is a no-op.

## Configuration

None required.

## Requirements

Bundled with Encre Agent; no extra setup.
