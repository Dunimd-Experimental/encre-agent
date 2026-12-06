# Images

Processes image files: inspect metadata, OCR text, convert formats, and understand image content.

## What it does

A set of image-processing operations built on the relevant tooling:

- **Inspect** — read dimensions, format, mode, and other metadata.
- **OCR** — extract text from images (scans, screenshots, photos of text).
- **Convert** — change format (e.g. PNG↔JPEG↔WebP).
- **Understand content** — visually describe what the image shows.

The skill documents when to use it (and when not to), the processing workflow, tool selection, best practices, common pitfalls, and pairing with other tools.

## How to use

Identify the operation needed, then run the corresponding tool with the image path. Follow the workflow for multi-step jobs and verify the result.

## Configuration

None required.

## Requirements

Bundled with Encre Agent; requires Pillow (and an OCR engine such as pytesseract) for the text/image operations.
