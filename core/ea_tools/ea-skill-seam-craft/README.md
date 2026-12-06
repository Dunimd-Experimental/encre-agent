# Seam Craft

Render-correctness doctrine for scene-to-scene seams in HyperFrames launch videos — the prerequisites that make transitions composite correctly on the master timeline.

## What it does

This is the **render-correctness doctrine** for PLV scene-to-scene seams: the prerequisites and master-timeline mechanics that make any transition composite correctly, independent of which specific transition is chosen. The per-transition catalog (crossfade, push-slide, zoom-through, cut-the-curve, …) lives in the transition registry — this is the doctrine underneath all of them.

- **Stage ground prerequisite (white-flash guard):** several transitions open a window where the two wrappers' summed opacity < 1, so whatever is *behind* them shows through. If the assembled `index.html` `#root` has no opaque background, the renderer composites the dip over default **white** → a white flash at every seam, glaring on dark films. The assembler must paint the stage: `#root { background: var(--canvas-deep, var(--canvas, #000)) }` (`assemble-index.mjs` now emits this).
- **How the injector applies a transition:** overlapping scene wrappers, holding final frames, ping-ponging tracks, and stamping lint-clean template code onto the master timeline.
- **Tier-B-ready:** pure transform / opacity / filter on the two scene clip wrappers (`#el-<sid>`), no injected overlay DOM, no per-scene cooperation. Overlay families and shader transitions are deferred to later phases.

## How to use

Load when assembling the master timeline / `index.html`, when a white flash appears at a cut or crossfade seam (especially on dark films), when reasoning about why a transition opacity dip shows through, or when verifying the render-side mechanics of how overlapping scene wrappers blend.

## Configuration

None required.

## Requirements

Bundled with Encre Agent; operates within a HyperFrames launch-video project.
