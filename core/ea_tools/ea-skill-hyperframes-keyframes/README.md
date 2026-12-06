# HyperFrames Keyframes

Keyframes as a pose contract in HyperFrames: visible states, continuous subject identity, seek-safe runtime, and verified pixels.

## What it does

The skill defines how to author keyframes that prove a motion prompt. The procedure: identify the animated subject, visible states, final state, and runtime; choose the **smallest mechanism that proves the prompt** (read `references/keyframe-patterns.md` only if the mechanism is unclear); author seek-safe keyframes in the declared runtime (build synchronously, register the runtime instance); then verify with `hyperframes lint`, `hyperframes check`, `hyperframes keyframes`, one focused `--shot`, and snapshots at proof times. If proof fails, fix the source keyframes and rerun the smallest failing diagnostic before rendering.

## How to use

Trigger it when authoring keyframe-driven animation in HyperFrames. Use `hyperframes-animation` for broad scene recipes and `hyperframes-cli` for full command docs; use `references/keyframe-patterns.md` only for choosing implementation mechanisms, not visual style.

## Configuration

None required; a HyperFrames project.

## Requirements

Bundled with Encre Agent; a HyperFrames checkout.
