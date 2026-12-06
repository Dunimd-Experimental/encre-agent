# Byted Seedance Video Generate

Generates videos using the Seedance models (Doubao Seedance 1.0 / 1.5) from text prompts, images, or reference materials.

## What it does

A video-generation skill with three input modes:

- **Text prompt** — describe the scene; the model generates the video.
- **Image (first/last frame)** — create a video anchored to a starting and/or ending frame.
- **Reference materials** — pass reference images, videos, or audio to condition the generation.

The skill wraps the model API, handles the environment variables, and returns both the script-level and final return info (video URL / path, status, error on failure).

## How to use

Trigger it when the user wants to generate videos from text descriptions, create videos based on images (first/last frame), create videos with reference materials, or asks for video-generation capabilities. Choose the input mode that matches the user's assets.

## Configuration

Requires the Seedance/Volcengine environment variables documented in the skill (API key, base URL, and model settings).

## Requirements

Bundled with Encre Agent; requires Volcengine Seedance credentials.
