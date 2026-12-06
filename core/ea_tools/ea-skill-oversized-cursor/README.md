# Oversized Cursor

The house oversized macOS cursor technique for HyperFrames launch videos.

## What it does

A deliberately oversized macOS-style pointer travels the frame as a visible protagonist — entering off-screen, walking the eye to the next point of interest, clicking to cause the next thing, then leaving.

- **Load it** whenever a scene involves cursor/pointer-led action, kicks off a UI scene, ignites a morph/transition/typing run with a click, or reads static/dead/stale and needs cheap high-yield motion.
- **Entry law:** the cursor always enters from off-screen, canonically from below at `top: 115–120%` to the first target in one decelerating glide. Never opacity-fade in at a resting position, and never mask-reveal (it reads as a glitch).
- **Hot-spot:** the arrow **tip**, not the box center. Land the tip on the target center and pivot all press-scaling on the tip (`transformOrigin: 21% 14%` for the house-arrow path in a 24-unit viewBox).
- **Click ignites the next beat.** The exit law is a cross-scene handoff.

## How to use

Load it before composing any scene with pointer action. Follow the entry, targeting, click, and exit laws, and verify against the checklist (off-screen entry, tip on target, press scaling on the tip, one decelerating glide).

## Configuration

None required.

## Requirements

Bundled with Encre Agent; requires the HyperFrames runtime.
