# Audio

Processes audio files for the agent: inspect, convert, transcribe, and extract audio from video.

## What it does

An audio-processing skill for common media tasks:

- **Inspect** — read an audio file's metadata (duration, sample rate, channels, codec).
- **Convert** — transcode between formats (mp3, wav, m4a, flac, ogg) with a chosen bitrate/quality.
- **Transcribe** — turn speech audio into text (via the `media` tool / Whisper).
- **Extract** — pull the audio track out of a video file.

It also documents when *not* to use audio processing (e.g. when the task is about video visuals), the processing workflow, and how to pick the right tool (`ffmpeg` / `ffprobe`).

## How to use

Trigger it when the user provides an audio file or asks to work with audio. The skill walks through the workflow (identify → choose operation → run `ffmpeg`/`ffprobe` → verify output) and pairs naturally with the `media` tool for transcription.

## Configuration

None required.

## Requirements

Bundled with Encre Agent; requires `ffmpeg`/`ffprobe` on PATH for conversion and inspection.
