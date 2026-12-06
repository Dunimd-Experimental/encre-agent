# Motion Graphics

A dispatch entry for a short, design-led motion graphic — asset-first, autonomous by design, built through verification without intermediate review.

## What it does

The workflow is split by the search decision into categories. It is **autonomous by design**: at most one clarifying question, then build through verification. Steps:

- **Step 0 Initialize** — create `PROJECT_DIR = videos/<project-name>/`.
- **Step 1 Plan** (subagent: Director Part 1) — design the shot around real material.
- **Step 2 Source ◇** (media-use, conditional) — run only when the chosen category declares assets (`asset_needs: []` for pure code/text categories).
- **Step 3 Design** (subagent: Director Part 2).
- **Step 4 Build** (subagent: Builder, reuse-first).

Rendering is user-gated: after checks and proof snapshots pass, ask the canonical "preview first, or render?" question. The intent layer routes here directly without run-shape questions.

## How to use

Trigger it on a short design-led motion graphic (kinetic type, charts/stats, logo reveal, etc.). Read a `BRIEF.md` first if present, then initialize, plan, source (if assets are needed), design, and build.

## Configuration

None required beyond the HyperFrames runtime and `media-use` for sourced assets.

## Requirements

Bundled with Encre Agent; HyperFrames plus the director/builder sub-agent scaffolding.
