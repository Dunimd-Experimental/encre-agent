# Obsidian Bases

Creates and edits Obsidian Bases (`.base` files) — views, filters, formulas, and summaries.

## What it does

Obsidian Bases are declarative database views over your vault. This skill builds and validates them:

1. Create the file with valid YAML.
2. Define the **scope filters** (tag / folder / property / date).
3. Add **formulas** (computed properties).
4. Configure **views** (table / cards / list / map, with ordering).
5. Validate the YAML — no syntax errors, all referenced properties and formulas exist, and common issues fixed (unquoted special YAML chars, mismatched quotes, referencing `formula.X` without defining `X`).
6. Test in Obsidian.

Global filters apply to all views; a single filter string or a recursive filter object with exactly one key (`and`/`or`/`not`). Formula properties can be shared across views with display names and settings, plus custom summary formulas.

## How to use

Trigger it when the user wants to create or edit an Obsidian Base. Follow the create → scope → formulas → views → validate → test workflow.

## Configuration

None required.

## Requirements

Bundled with Encre Agent; requires Obsidian with the Bases feature.
