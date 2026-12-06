# HyperFrames Core

The HyperFrames composition contract — how to build one renderable project.

## What it does

This is the technical contract for a composition: an HTML file whose DOM declares timing with `data-*` attributes, whose animation runtime is seekable, and whose media playback is owned by the framework. It covers composition structure, `class="clip"`, tracks, sub-compositions, variables, framework-owned media playback, deterministic-render rules, and validation. It documents the two root forms (not interchangeable), that the root must be sized (a silent layout bug otherwise), the single paused timeline, and the non-negotiable rules that automated gates may miss. It also covers Tailwind projects and the `STORYBOARD.md` / `SCRIPT.md` plan formats.

## How to use

Read it **before** writing composition HTML. The body is the build guide; per-topic detail lives in `references/` (read on demand). For animation runtime specifics, go to `hyperframes-animation` → `adapters/<runtime>.md`; for creative direction, `hyperframes-creative`.

## Configuration

None required; a HyperFrames project.

## Requirements

Bundled with Encre Agent; a HyperFrames checkout.
