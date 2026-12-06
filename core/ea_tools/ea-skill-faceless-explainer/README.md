# Faceless Explainer

Turns arbitrary text — an article, notes, a topic, a brief — into a faceless explainer video: no site or footage to capture, so the visuals are invented per scene (typography, abstract graphics, diagrams, data-viz).

## What it does

The skill builds a text-driven explainer in HyperFrames. Because there is no capture step and no real asset inventory, every visual is designed downstream. The orchestrator works in `videos/<project>/` through a fixed pipeline:

- **Step 0 Setup** → `hyperframes.json`
- **Step 1 Brief** (no capture) → `capture/extracted/`
- **Step 2 Design System** → `frame.md`
- **Step 3 Storyboard and Script** → `STORYBOARD.md`, `SCRIPT.md`
- **Step 3.1 Audio** → `audio_meta.json`
- **Step 4 Visual Design** → enriched `STORYBOARD.md`
- **Step 5 Frames** (one sub-agent per frame) → `compositions/frames/NN-*.html`, `index.html`
- **Step 6 Final Render** → `renders/video.mp4`

Steps 0, 3, and 6 are user-gated. Motion and design rules live in `hyperframes-animation` and `hyperframes-creative`, not in this skill.

## How to use

Trigger it for topic explainers, concept breakdowns, how-tos, and listicles built from text. Not for videos built from a website (use `/product-launch-video`); if unclear, route to `/hyperframes`.

## Configuration

None required beyond the HyperFrames runtime.

## Requirements

Bundled with Encre Agent; requires a HyperFrames checkout and the `hyperframes-core`/`hyperframes-animation` skills.
