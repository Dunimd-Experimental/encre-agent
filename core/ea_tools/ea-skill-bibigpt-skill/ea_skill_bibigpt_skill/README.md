# BibiGPT

Summarizes videos, audio, and podcasts from the terminal using the BibiGPT CLI (`bibi`).

## What it does

A thin wrapper around the BibiGPT command-line tool for content summarization:

- **Summarize** — feed a URL (video, audio, or podcast) to `bibi` and get a Markdown summary on stdout.
- **Auth** — configure the BibiGPT account so the CLI can call the summarization service.

## How to use

Trigger it when the user wants a summary of a video/audio/podcast URL. Install the CLI if missing (`winget install BibiGPT --source winget` on Windows, or download the macOS/Homebrew build from bibigpt.co), verify the install, authenticate, then run `bibi summarize <url>`.

## Configuration

BibiGPT account authentication (set up during the install/verify step).

## Requirements

Bundled with Encre Agent; requires the BibiGPT CLI installed and authenticated.
