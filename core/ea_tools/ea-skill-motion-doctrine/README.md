# Motion Doctrine

The gateway motion law for HyperFrames — load it **first** before composing any animation or video.

## What it does

A high-level motion doctrine that makes a multi-scene video feel like **one continuous camera move** rather than a series of disconnected clips. It defines the vector law (how you exit determines how you enter), the film's current, carrier elements, causal motion, the Seam Gate, and the ban on idle wobble (motion must perform, not breathe). It supersedes generic/upstream motion guidance and routes to `cut-the-curve`, `oversized-cursor`, and `seam-craft`.

The four rules that govern every seam:

1. **Axis** — stays on x/y/z; never trade axes across a cut.
2. **Direction** — never mirror. On Z, direction is the sign of the scale change (growing = push, shrinking = pull); a receding exit answered by a grow-from-small entry is the most common violation.
3. **Speed** — entry initial velocity ≈ exit final velocity, via mirrored eases (`power4.in` / `power4.out`); incoming picks up ≥50% through a notional path.
4. **Phase** — the cut lands mid-motion on both sides; settling before the cut or starting after it reads as a dead beat.

## How to use

Load it before composing any HyperFrames video. Author in order: vector ledger `ledger.json` → stamp master seams (`scripts/seam-stamp.mjs --ledger ledger.json --write index.html`) → sustained-motion route per phase → carriers and causes → build comps → verify (`scripts/seam-gate.mjs`). Hand-author only Tier-A morphs and match-cuts.

## Configuration

None required.

## Requirements

Bundled with Encre Agent; requires the HyperFrames runtime and its seam scripts.
