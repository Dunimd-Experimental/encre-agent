# Changelog Video

Turns a weekly changelog `.md` into a finished, branded changelog video — square 1080, ~45–60s, Annie VO, animated brand background, mock-UI visualizations, low-key captions.

## What it does

A self-contained video-production pipeline. It loads `motion-doctrine` (plus `cut-the-curve`, `oversized-cursor`/`seam-craft` when needed, and `captions-overlay`) for the motion law; this skill supplies the changelog-specific logic. The prime directive is **visualize, don't list**: every theme is illustrated by an animated mock of the actual UI acting out the change, never text bullets. Each theme/item is routed through `references/visualization-registry.md` (ui-recreate / ui-analog / terminal / checklist) before the script is written.

The six-stage pipeline:

1. **Parse + editorial cut** — extract week range, headline stats, themes, items; enforce a 45–60s budget (title ≤2s, outro ≤3.5s, ~9–12s per theme, ≤3 spoken items per theme).
2. **Visualization routing** — pick the registry surface and the 2–4 sequenced actions each mock performs.
3. **Two-layer script** — spoken vs display token lines; technical terms carry a `spoken` phonetic form from `references/lexicon.json` while `display` keeps standard spelling.
4. **VO — Annie (HeyGen, pinned voice)** — generate `voiceover.mp3` + word timestamps, then align spoken timestamps back to display tokens into `captions.json`.
5. **Build** — follow `references/build-spec.md` (brand tokens, fonts, animated background, scene scaffold, caption rail, one rationed green moment per scene), then the doctrine seam order.
6. **Gates** — `hyperframes check` with 0 errors, `seam-gate.mjs verify` with 0 fails, spot-check beats, and render only when asked.

## How to use

Trigger when the user provides a changelog / digest markdown and wants the weekly video, or says "changelog video". It produces a lint-clean, seam-gate-green HyperFrames project in `projects/active/weekly-changelog-<range>/`. Fonts, background, lexicon, and scripts ship inside the skill.

## Configuration

Requires the `heygen` CLI ≥0.3.0 authenticated (`heygen auth login --oauth`). The skill runs from the HyperFrames repo root and uses the tracked `hyperframes-media` TTS helper.

## Requirements

Bundled with Encre Agent; requires the `motion-doctrine` (and related) skills and a HyperFrames checkout. `bun`/`node` for the build gates.
