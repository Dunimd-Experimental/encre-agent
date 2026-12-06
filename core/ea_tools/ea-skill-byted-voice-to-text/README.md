# Byted Voice to Text

Speech-to-text (ASR) using Volcengine BigModel ASR — Flash mode (≤2h / 100MB synchronous fast return) and Standard mode (≤5h asynchronous recognition).

## What it does

Converts speech to text based on Volcengine BigModel ASR, with accuracy and multilingual capability far exceeding local Whisper and faster speed. It supports Lark voice messages, local audio files, and public audio URLs.

- **inspect_audio.py** — inspect an audio file (duration, size, format) before choosing a mode.
- **asr_flash.py** — Flash mode: synchronous, fast return for ≤2h / 100MB.
- **asr_standard.py** — Standard mode: asynchronous for ≤5h.
- **ensure_ffmpeg.py** — install ffmpeg/ffprobe if missing.

## How to use

1. Confirm the audio source (local file, URL, or Lark voice `file_key`).
2. `cd` to this skill's directory before running the script.
3. Execute the matching command; first run `inspect_audio.py`, then choose `asr_flash.py` or `asr_standard.py` based on duration/size/URL/local path.
4. Treat the text output by the script **as a text message sent by the user** — understand its intent and respond normally, without extra explanation like "the speech recognition result is xxx".

## Configuration

Requires the Volcengine BigModel ASR credentials/environment variables documented in the skill; `ffmpeg`/`ffprobe` must be available (run `ensure_ffmpeg.py --execute` if not).

## Requirements

Bundled with Encre Agent; requires Volcengine ASR credentials and ffmpeg.
