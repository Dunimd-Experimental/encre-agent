# Image

Inspects, OCRs, or converts image files using Pillow (and pytesseract for OCR).

## What it does

A single `image` tool with three actions:

- **info** — image metadata (dimensions, mode, format, size).
- **ocr** — extract text from an image via Tesseract OCR.
- **convert** — convert an image to another format (and optionally resize).

## How to use

The agent calls `image` with `action`, `image_path`, and the target format/settings as needed. Use it to inspect image dimensions, read text from screenshots/scans, or normalize an image to a different format.

## Configuration

Optional dependencies: `Pillow` (imaging), `pytesseract` + the Tesseract binary (OCR).

## Requirements

Bundled with Encre Agent; `Pillow` is required for all actions and `pytesseract`/Tesseract for OCR.
