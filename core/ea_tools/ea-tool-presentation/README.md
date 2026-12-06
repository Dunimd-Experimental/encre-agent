# Presentation

Reads, creates, and edits PowerPoint (`.pptx`) presentations via python-pptx, including slides, titles, bullet bodies, and tables.

## What it does

A presentation tool with six actions:

- **read** — read the slide structure.
- **extract_text** — pull text out of the deck.
- **info** — metadata (slide count, dimensions, author).
- **create** — create a new deck.
- **add_slide** — append a slide (title strings or `{title, content}`).
- **list_slides** — list slide titles.

## How to use

Call `presentation` with the `action` and a `file_path` (plus content for create/add_slide). For `add_slide`, the slide title is the first line inside the content; `slide_type` may be blank/title/content/two_content/section_header.

## Configuration

Optional dependency group `all`: `python-pptx>=1.0`.

## Requirements

Bundled with Encre Agent; `python-pptx>=1.0` must be installed.
