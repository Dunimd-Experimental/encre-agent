# Newsletter Generation

Generates researched newsletters, email digests, weekly roundups, and industry briefings.

## What it does

A two-phase research-and-curation workflow that combines multiple sources with original commentary and formats the result for email or web.

- **Phase 1 — Planning:** pin the parameters (topic, audience, cadence, length) and choose the structure (top stories, quick links, deep dive).
- **Phase 2 — Research and Curation:** gather candidates with several searches per topic (varying phrasing, date constraints, English + local language), then verify each item before including it.

It aims for **2–3× the number of items intended to publish**, so curation is a real choice rather than a filler. Output is ready-to-publish Markdown.

## How to use

Trigger it on "write a newsletter", "weekly digest", "industry briefing", or "email roundup". If the user didn't specify parameters, state the defaults once at the top so they can correct them.

## Configuration

None required.

## Requirements

Bundled with Encre Agent; uses the agent's web search and web-fetch tools.
