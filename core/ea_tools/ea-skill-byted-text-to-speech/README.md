# Byted Text to Speech

Converts text to speech with Volcengine Doubao voice synthesis (HTTP chunked/SSE unidirectional V3) — pick a voice, tune speed/pitch/volume, choose an output format, filter Markdown, and read LaTeX.

## What it does

Turns a block of text into a playable audio file through the Doubao speech synthesis API (V3 HTTP unidirectional streaming). The bundled `scripts/text_to_speech.py` handles authentication, streaming assembly, and file output, and returns a JSON result with the local path.

Key capabilities:

- **Voice selection** — pick from the available Doubao voices.
- **Prosody** — tune speed, pitch, and volume.
- **Formats** — mp3, pcm, or ogg_opus.
- **Markdown filtering** — strip Markdown syntax so it isn't read aloud.
- **LaTeX** — read documents containing math formulas correctly.

## How to use

1. Verify `MODEL_SPEECH_API_KEY` is present (never echo the value).
2. Decide the target: voice, format, and whether the text contains Markdown or math.
3. Run `scripts/text_to_speech.py` with the flags, writing to a deterministic `--output` path.
4. Parse the JSON result: `status`, `local_path`, `format`, and `error` on failure.
5. Report the path (and duration/size) so the user can play or download it.

## Configuration

Requires `MODEL_SPEECH_API_KEY`. The script returns `{"status": "success"|"error", "local_path": "...", "format": "...", "error": "..."}` — treat anything other than `status == "success"` as a failure and surface `error` verbatim.

## Requirements

Bundled with Encre Agent; requires the Doubao speech API key.
