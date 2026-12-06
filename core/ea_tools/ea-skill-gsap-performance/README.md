# GSAP Performance

Official GSAP skill for performance — prefer transforms, avoid layout thrashing, `will-change`, and batching.

## What it does

The skill gives the rules that keep GSAP animations at smooth 60fps. Animating **transform** (`x`, `y`, `scaleX`, `scaleY`, `rotation`, `rotationX`, `rotationY`, `skewX`, `skewY`) and **opacity** keeps work on the compositor and avoids layout and most paint; GSAP's `x`/`y` use transforms by default, so prefer them over `left`/`top`. It covers `will-change` hints, batching reads and writes to avoid layout thrash, staggering many elements/lists, frequently updated properties (e.g. mouse followers), ScrollTrigger performance, and reducing simultaneous work.

## How to use

Trigger it when optimizing GSAP animations, reducing jank, or when the user asks about animation performance, FPS, or smooth 60fps. Apply the best-practice rules rather than brute-force optimizations.

## Configuration

None required.

## Requirements

Bundled with Encre Agent; GSAP must be available.
