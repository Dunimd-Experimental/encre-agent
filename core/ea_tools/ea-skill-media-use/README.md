# Media Use

An agent-side media OS for HyperFrames: resolves BGM, SFX, images, icons, brand logos, voices, and color grades into frozen local files or paste-ready blocks, with ledger records.

## What it does

Provides the `resolve` verb to turn a named media asset into a frozen local file or a paste-ready block, and records it in a ledger for reuse. It can:

- **Resolve** BGM, SFX, image, icon, brand logo, voice, color grade, or LUT from the catalog.
- **Generate** missing assets via TTS, music, and image models when the catalog doesn't match.
- **Produce** voiceover, transcription, captions, and background removal through one shared audio engine.
- **Operate** on media (cut, reframe, transform) and reuse assets across projects.

Requires `heygen` ≥ v0.3.0 uniformly; the free-usage path signs in with `--oauth`, while an API key bills credits instead. `--doctor` nudges outdated CLIs to update.

## How to use

Install `heygen` first, then `resolve` the needed asset (e.g. `bgm001` → `.media/audio/bgm/bgm001.mp3`). Run a proactive media-opportunity pass to catch assets the user hasn't named yet.

## Configuration

Requires `heygen` ≥ v0.3.0 (`heygen auth login --oauth` or an API key).

## Requirements

Bundled with Encre Agent; requires the `heygen` CLI and the HyperFrames toolchain.
