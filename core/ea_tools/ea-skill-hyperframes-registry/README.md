# HyperFrames Registry

Installs, discovers, and wires registry blocks and components into HyperFrames compositions.

## What it does

The skill covers the registry: reusable blocks and components installable via `hyperframes add <name>`, discovery via `hyperframes catalog`, install locations, block sub-composition wiring, component snippet merging, and authoring a new block or component to contribute upstream (idea → scaffold → validate → PR). After install, the CLI prints which files were written and a snippet to paste into the host composition; wiring a block requires adding `data-composition-id` (matching the block's internal composition ID), `data-start`, and `data-track-index` attributes.

## How to use

Trigger it when running `hyperframes add` or `hyperframes catalog`, installing one item or every block matching a tag, wiring an installed item into `index.html`, or working with `hyperframes.json`. A positional value resolves as an exact item name first, then as a tag (installing every block with that tag); registry dependencies are installed before the requested item. `hyperframes add` works only for blocks and components — use `hyperframes init <dir> --example <name>` for examples.

## Configuration

None required; a HyperFrames project with the registry.

## Requirements

Bundled with Encre Agent; a HyperFrames checkout.
