# JSON Canvas

Creates and edits JSON Canvas (`.canvas`) files for mind maps, flowcharts, project boards, and Obsidian canvases.

## What it does

Implements the JSON Canvas Spec 1.0. A `.canvas` file has two top-level arrays, `nodes` and `edges`; array order determines z-index (first = bottom, last = top). Node attributes include `text`, `file`, `link`, and `group`; edge attributes define connections.

Key conventions:

- Text nodes use `\n` for line breaks (a literal `\\n` renders as backslash + n).
- Groups nest nodes visually.
- Colors and connections are expressed per the spec.

## How to use

Create or load the `.canvas` file, then add/update nodes, edges, and groups. Preserve array ordering to control stacking.

## Configuration

None required.

## Requirements

Bundled with Encre Agent; no extra setup.
