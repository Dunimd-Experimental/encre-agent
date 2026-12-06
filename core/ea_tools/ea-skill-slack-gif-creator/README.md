# Slack GIF Creator

Knowledge and utilities for creating animated GIFs optimized for Slack.

## What it does

A toolkit providing utilities and knowledge for creating animated GIFs that meet Slack's constraints. The core workflow:

1. **Create builder** — initialize the GIF frame builder.
2. **Generate frames** — draw the animation using PIL primitives (circles, polygons, lines, etc.).
3. **Save with optimization** — write the optimized GIF for Slack.

It also covers drawing graphics and working with user-uploaded images, which are loaded with PIL (`from PIL import Image; uploaded = Image.open('file.png')`) and used directly or as color/style references.

## How to use

Trigger when users request animated GIFs for Slack, e.g. "make me a GIF of X doing Y for Slack."

## Configuration

None required.

## Requirements

Bundled with Encre Agent; requires Pillow for image primitives.
