# HyperFrames CLI

The HyperFrames CLI development loop — scaffold, author, lint, check, preview, render, and verify.

## What it does

The skill drives the `hyperframes` CLI through a complete authoring loop. It requires Node.js 22+ and FFmpeg, and runs as `npx hyperframes ...` unless a project wrapper is present (obey the wrapper when present). The loop:

1. **Scaffold** — `hyperframes init <project>` or capture a site (pass `--non-interactive --example=<name>` in non-TTY).
2. **Author** — write the composition per `/hyperframes-core`.
3. **Fast feedback** — `hyperframes lint` after the first HTML pass and after structural changes.
4. **Final gate** — `hyperframes check` (reruns lint, then audits runtime errors, failed requests, layout, `*.motion.json` assertions, and WCAG contrast; `--strict` gates warnings).
5. **Sub-composition smoke test** — inspect mounted scenes when `index.html` mounts `data-composition-src`.
6. **Studio preview** — `hyperframes preview`, hand the timeline URL to the user, ask whether to revise or render.
7. **Render** — draft quality for iteration, high quality for delivery, only after approval.
8. **Verify** — confirm the file exists, is non-empty, and has a plausible duration.

## How to use

Trigger it on any HyperFrames authoring or render task. Read the matching reference before running a command; follow the loop in order and gate each step.

## Configuration

Requires Node.js 22+ and FFmpeg, plus the `hyperframes` CLI (or the project wrapper).

## Requirements

Bundled with Encre Agent; a HyperFrames checkout.
