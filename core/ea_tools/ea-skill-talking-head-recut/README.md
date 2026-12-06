# Talking Head Recut

Packages an existing talking-head, interview, or podcast video with timed, designed graphic-overlay cards.

## What it does

The skill takes a recorded talking-head clip and layers **timed graphic overlays** on top of it — kinetic titles, lower-thirds, data callouts, quotes, side panels, and picture-in-picture — synced to the transcript, on a 16:9 / 9:16 / 4:5 canvas. The clip itself plays untouched underneath.

- **Agent-designed cards:** there is no fixed archetype list — the overlays emerge from what the transcript actually says.
- **HTML written in conversation:** the agent designs and writes each card's HTML directly in the conversation, then assembles a single composition HTML.
- **Render via hyperframes:** the assembled HTML is rendered to an MP4 through the hyperframes pipeline.

## How to use

Trigger it when the user wants to repackage an existing talking-head / interview / podcast recording with designed overlay cards. Read `BRIEF.md` first, check the environment and working directory, extract audio + metadata (duration, width, height, fps), transcribe with local Whisper, design the overlay cards, assemble the HTML, and render. This is not for plain subtitles (use `/embedded-captions`); if the request is unclear, route to `/hyperframes`.

## Configuration

Requires FFmpeg and a local Whisper installation for transcription, plus the hyperframes toolchain for rendering.

## Requirements

Bundled with Encre Agent; needs the hyperframes rendering stack and a local Whisper model.
