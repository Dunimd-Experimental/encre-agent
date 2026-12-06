# Video Breakdown

Decomposes a video into frame-by-frame segments with keyframe images and timing.

## What it does

A self-contained video analysis skill with no external backend: FFmpeg segments a video into scene/frame slices and outputs keyframe images plus their timings, which the agent can then reason about frame by frame.

- **Process a URL** directly with `scripts/process_video.py "<url>"`.
- **Upload a local file** with `scripts/video_upload.py "<path>"` to get a TOS URL, then run `process_video.py` on that URL.
- The keyframe images + timings feed downstream analysis (scene detection, hook analysis, creative review).

## How to use

Trigger it when you need to break a video into analyzable segments — visual keyframe review, scene-by-scene inspection, or feeding other analysis skills. Requires FFmpeg installed locally; for local uploads, TOS credentials must be configured.

## Configuration

Requires FFmpeg on PATH. For the local-upload path, configure the TOS bucket/credentials used by `video_upload.py`.

## Requirements

Bundled with Encre Agent; requires FFmpeg and (for local uploads) TOS credentials.
