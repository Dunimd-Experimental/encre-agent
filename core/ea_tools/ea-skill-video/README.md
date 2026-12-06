# Video

Video file processing — inspect media info, convert formats, extract audio, extract frames, compress, trim, screenshot a frame, and transcribe speech.

## What it does

A workflow skill for working with video files end-to-end:

- **Inspect media info** — codec, resolution, duration, bitrate.
- **Convert formats** — transcode between containers/codecs.
- **Extract audio** — pull the soundtrack as a standalone audio file.
- **Extract frames** — save frames for thumbnails or analysis.
- **Compress** — reduce file size with a quality/size trade-off.
- **Trim** — cut a sub-range of the video.
- **Screenshot a frame** — capture a single frame at a timestamp.
- **Transcribe speech** — speech-to-text over the audio track.

## How to use

Trigger when the user asks to process a video file. The skill provides tool selection (ffmpeg/ffprobe), best practices, and common pitfalls to avoid.

## Configuration

None required.

## Requirements

Bundled with Encre Agent; needs FFmpeg/ffprobe installed.
