# Writing Guidelines

Audits docs and prose line by line against a versioned style handbook.

## What it does

A line-level writing audit skill that checks voice, tone, sentence structure, terminology, capitalization, punctuation, and formatting against the current upstream style rules.

- **Concrete findings** — specific lines with the exact violation, not vague advice.
- **Rules fetched live** from upstream (`web_fetch`, retried once with `curl -sL`); if both fail it reports the handbook as unavailable and never fabricates rules.

## How to use

Trigger it on "audit this document", "check this writing against the style guide", or "review this prose". It fetches the current rules first, then produces the findings list.

## Configuration

None required.

## Requirements

Bundled with Encre Agent; needs network access to fetch the current style handbook.
