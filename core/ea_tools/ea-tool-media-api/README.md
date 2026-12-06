# Media API

Wraps the active backend's multimodal capabilities: transcription, translation, embeddings, and moderation.

## What it does

Four tools that call the configured backend's multimodal endpoints:

- **transcribe_audio** — convert speech in an audio file to text using the backend's Whisper-compatible transcription model. Prefer it over generic OCR for spoken content; pass an ISO language code to improve accuracy on non-English audio.
- **translate_audio** — translate speech in an audio file directly into English text in a single step; prefer it for non-English source when English output is wanted. Output is always English.
- **create_embeddings** — generate vector embeddings for text inputs; powers semantic search, clustering, and similarity. Returns a JSON sample of the first few dimensions per input (truncated to 5 for display).
- **create_moderation** — classify text against a moderation policy to flag harmful/unsafe content, returning per-category results.

Each returns an unsupported error if the active backend does not implement the operation.

## How to use

Call the matching tool for the task: `transcribe_audio` / `translate_audio` for audio files (mp3/wav/m4a), `create_embeddings` for text (single string or JSON array), `create_moderation` for screening text. Not for live captioning, same-language transcription, or chat completions.

## Configuration

None beyond the active backend (which must implement the relevant operation).

## Requirements

Bundled with Encre Agent; backend-dependent.
