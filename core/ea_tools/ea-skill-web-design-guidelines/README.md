# Web Design Guidelines

Audits UI against the Web Interface Guidelines (accessibility, focus, keyboard, forms, motion, dark mode, copy).

## What it does

A design-audit skill that checks a UI against the current upstream Web Interface Guidelines and returns terse, actionable findings rather than an essay.

- **Categories covered:** accessibility, focus rings, keyboard interaction, form semantics, motion, dark mode, and copy.
- **Findings style:** concrete and actionable — what to fix, where, and why.
- **Guidelines source:** fetched live from upstream (`web_fetch`, retried once with `curl -sL`); if both fail, it reports the guidelines as unavailable and audits only the categories it can verify — it never invents rule numbers.

## How to use

Trigger it with `review-my-UI`, `check-accessibility`, or `audit-design` on a page. It fetches the current rules first, then produces the findings list.

## Configuration

None required.

## Requirements

Bundled with Encre Agent; needs network access to fetch the current guideline rules.
