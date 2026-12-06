# Cut the Curve

A catalog of velocity-matched seam techniques for seamless motion transitions between scenes.

## What it does

Provides 5 velocity-matched **seams** plus 2 in-scene techniques:

- **Seams:** zoom-through, inverse-zoom, cut-the-curve, waterfall, rack-focus.
- **In-scene:** waterfall-entry, nudge-curve.

It prescribes the numeric rules that make a seam read as one continuous motion: 12% partial travel with mirrored `power4` easing, the **Z-direction scale-sign rule** (which way scale moves per direction), 10px / 18–20px motion blur, and a 10/65/25 slide-distance ratio. GSAP implementation templates live in `examples/gsap-implementation.md`.

## How to use

Trigger when transitioning between scenes in a motion piece. Pick the seam that matches the velocity of the outgoing/incoming shots, apply the prescribed easing and travel values, and glue the scenes on the shared motion curve.

## Configuration

None required.

## Requirements

Bundled with Encre Agent; intended for use alongside the `motion-doctrine` / HyperFrames skills.
