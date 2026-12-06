# WhatsApp Styling Guide

Formats text for WhatsApp: `*bold*`, `_italic_`, `~strike~`, monospace, bullets, and quotes — with no markdown headings or tables.

## What it does

WhatsApp renders a small, strict subset of formatting. Markdown that looks fine elsewhere (`**bold**`, `# heading`, tables) arrives as literal asterisks and hashes. This skill keeps outgoing WhatsApp text readable by converting a normal draft into WhatsApp-safe formatting.

## How to use

Use before sending any styled message to WhatsApp. The conversion workflow:

1. Draft the message normally.
2. Convert headings to bold caps lines; drop the `#`.
3. Convert `**text**` → `*text*`.
4. Flatten tables into `* Label: value` lines.
5. Wrap identifiers, commands, and numbers in triple backticks.
6. Keep lines short (under ~60 characters) — long lines wrap badly on phones.
7. Re-read once, checking that no `#`, `**`, `|---|`, or `---` survived.

Prohibited patterns: markdown headings and tables must never be sent to WhatsApp.

## Configuration

None required.

## Requirements

Bundled with Encre Agent; no extra setup.
