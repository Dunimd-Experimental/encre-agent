# Embedded Captions

Embeds cinematic or themed captions onto existing footage, routed through the `/hyperframes` intent layer.

## What it does

The skill adds a caption rail plus per-identity design to a clip. It picks **one identity** from a 36-entry `CATALOG.md` (engine/compiler derived by lookup — never a mode/category question), and drives a short deterministic pipeline:

1. **Decision gate** — refuse bad clips (no audio, wrong aspect).
2. Pick one identity from the catalog; `hyperframes init` (existing project dirs adopt any video as `source.mp4`).
3. `scripts/prepare.sh <project>` — matte, transcribe, and audio-envelope in parallel, then safe-zones v2 with scene palette/optics/lighting.
4. Author a small JSON of creative choices (read `safe-zones.json` first): **Cinematic** → `plan.json` → `fill-timings.cjs` → `fit-fonts.cjs` → `make-composition.cjs`; **Theme** → `theme.json` → `make-theme.cjs` (rail/panel/poem/takeover paradigms, with `anchor` as the quiet rail default).
5. **Visual QA** — `scripts/preview-frames.cjs` gives faithful composite previews in ~2s/frame with no render.
6. `render-and-composite.sh` → gates (timing, occlusion+hero, overflow, hand-off) → `final.mp4`.

Everything deterministic is computed or compiled, never hand-written.

## How to use

Trigger it when a finished clip needs captions in the HyperFrames style. Read `BRIEF.md` first if present; the pipeline confirms only the input (which clip) and announces the identity pick as a deferred ask.

## Configuration

None required beyond the HyperFrames runtime and the clip to caption.

## Requirements

Bundled with Encre Agent; requires a HyperFrames checkout with the `hyperframes` CLI and the bundled scripts.
