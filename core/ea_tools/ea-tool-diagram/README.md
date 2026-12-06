# Diagram

Renders text-based diagrams into images (Mermaid, Graphviz, PlantUML).

## What it does

A single `diagram` tool that converts textual diagram DSLs into rendered images and returns the image path plus diagnostics:

- **generate** — render the DSL source into a PNG/SVG image (flowcharts, sequence diagrams, architecture, UML).
- **save_source** — save the DSL source for later rendering.

Pick `diagram_type` to match the source syntax: `mermaid`, `graphviz`/DOT, or `plantuml`.

## How to use

The agent calls `diagram` with `diagram_type`, `action`, and the DSL `source` (or an existing source file). Use it to visualize flowcharts, sequence diagrams, architecture, or UML from DSL text instead of hand-drawing images.

## Configuration

Optional dependency: `requests>=2.31` (used to reach the Mermaid/PlantUML rendering endpoints when local renderers are unavailable).

## Requirements

Bundled with Encre Agent; a Mermaid/Graphviz/PlantUML renderer must be reachable (local CLI or the public rendering service).
