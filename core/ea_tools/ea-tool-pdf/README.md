# PDF

Extracts text and metadata from PDF documents using pdfplumber (preferred) or PyPDF2 as a fallback.

## What it does

A PDF reading tool with three actions. Two third-party libraries are supported, tried in order — `pdfplumber` first, `PyPDF2` as fallback:

- **read** — extract text per page, optionally constrained to a page range.
- **extract_text** — extract text from the whole document or a page range.
- **metadata** — page count plus title, author, producer, and creation date.

It is read-only (no page rendering or editing). Prefer it over OCR when the source is a real text PDF.

## How to use

Call `pdf` with an `action`, a `file_path`, and optionally a `page` range. For `read`/`extract_text`, pass 1-indexed page ranges or comma lists; for `metadata`, pass only the file. Prefer pdfplumber over generic OCR for born-digital PDFs; scanned documents need an OCR path instead.

## Configuration

Optional dependency group `all`: `pdfplumber>=0.10` (preferred), `pypdf>=4` (fallback).

## Requirements

Bundled with Encre Agent; `pdfplumber` (or `pypdf`) must be installed.
