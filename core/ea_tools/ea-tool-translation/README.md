# Translation

Translates text between languages, detects the source language, or lists available languages.

## What it does

A single `translation` tool multiplexing three operations — `translate`, `detect`, and `languages` — over a set of pluggable backends. The design goal is to "just work" for casual usage while still letting privacy-conscious users route traffic through a private engine.

## How to use

Call `translate` with the source text and target language; `detect` to identify the source language of a snippet; `languages` to list the available language codes/names. The tool picks an appropriate backend automatically and returns the translation result.

## Configuration

Optional dependency group: `deep-translator>=1.11`, `requests>=2.31`. A private translation backend can be configured to avoid sending text to a public service.

## Requirements

Bundled with Encre Agent; `deep-translator` and `requests` are installed on demand.
