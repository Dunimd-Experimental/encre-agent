# PPTX

Creates, reads, and inspects PowerPoint presentations via `python-pptx`.

## What it does

A presentation tool with these operations:

- **read** — extract the slide structure (text per slide) from an existing `.pptx`.
- **extract_text** — pull the text content out of a presentation.
- **info** — report presentation metadata (slide count, dimensions, notes).
- **create** — build a new presentation from slide definitions.
- **add_slide** — append a slide to an existing presentation (the slide title is the first line inside `content`).
- **list_slides** — list the titles of all slides.

Slide definitions passed to `create` are either plain title strings or `{title, content}` dicts. The `slide_type` can be `blank`, `title`, `content`, `two_content`, or `section_header`. Tables and images are not included in `read`/`extract_text` — use `info` to discover them, and `pptx-to-markdown` to convert.

## How to use

The agent calls the tool with an `action` and a file path. For `create`, pass `slides` (title strings or `{title, content}`) and optional `slide_type`. Re-read the saved file to verify the output.

## Configuration

Optional dependency: `python-pptx>=1.0` (extra `all`).

## Requirements

Bundled with Encre Agent; `python-pptx` is installed on demand when the tool is first used.
