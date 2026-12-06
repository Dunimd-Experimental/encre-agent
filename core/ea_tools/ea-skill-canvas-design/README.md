# Canvas Design

Creates original poster-quality art as a single `.pdf` or `.png`, in two steps: write a named design philosophy (`.md`), then render it on canvas.

## What it does

Builds a piece of visual art in exactly two steps:

1. **Design philosophy (`.md`)** — write a small aesthetic movement into a markdown file: the philosophy, the visual language, the subtle reference it deduces. It's a visual philosophy, not a layout template.
2. **Express it on the canvas** — render that philosophy as a single, museum-quality page in `.pdf` or `.png`. For PNG, draw at 2× with Pillow then downsample for smooth edges.

The result is roughly 90% visual design and 10% essential text. Hard rules govern the philosophy (a clear aesthetic stance, a deliberate visual language, a subtle reference) and the render recipe (dimensions, palette, typography, composition).

## How to use

Trigger it for posters, artwork, covers, and static visual pieces — not interactive, 3D, UI, or photo work. First write the `.md` philosophy, then render it; the skill carries the render recipe and canvas conventions.

## Configuration

None required.

## Requirements

Bundled with Encre Agent; uses Pillow for canvas rendering (installed on demand).
