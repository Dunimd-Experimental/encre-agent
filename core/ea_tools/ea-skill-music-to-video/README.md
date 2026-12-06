# Music to Video

Turns a music track into a beat-synced HyperFrames video — lyric video, slideshow, or kinetic promo.

## What it does

An orchestrator that makes music drive all the pacing. The audio comes from a file, a video you pull audio from, or a track from a mood brief. User-supplied images and videos are cut onto the same beat grid; a complete video can be made with zero assets. Narrated or ambiguous requests route to `/hyperframes`.

The workflow runs in `videos/<project>/`:

- **Step 0** — setup + BGM + inputs.
- **Step 1** — analyze the music (beats, tempo, energy).
- **Step 2** — frame skeleton, structure only.
- **Step 3** — fill plan (**user-gated checkpoint**).
- **Step 4** — build frames from the plan (one sub-agent per frame).
- **Step 5** — assemble.
- **Step 6** — verify + render (**user-gated checkpoint**).

Steps 3 and 6 are checkpoint gates per the hyperframes-core brief contract. In autonomous mode, post a summary as a heads-up and proceed.

## How to use

Trigger it on "make a video from this song", "lyric video", "beat-synced slideshow", or "kinetic promo for this track". Design and motion rules live in `references/` and the frame-worker sub-agent.

## Configuration

None required.

## Requirements

Bundled with Encre Agent; requires the HyperFrames runtime and frame-worker sub-agents.
