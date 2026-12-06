# Byted Seedream Image Generate

Generates high-quality images from text prompts using Volcano Engine Seedream models — 4.0, 4.5, and 5.0-lite.

## What it does

An image-generation skill with access to three Seedream model versions, each with unique capabilities for different use cases. It supports multiple artistic styles, multiple aspect ratios, reference-image style transfer, and batch generation of multiple images.

Features:

- **Model versions** — Seedream 4.0, 4.5, and 5.0-lite; pick the version suited to the task.
- **Styles & aspect ratios** — artistic styles and aspect ratios configurable per request.
- **Reference transfer** — convert reference images to different styles.
- **Batch** — generate multiple images in one call.

## How to use

Trigger it when users want to create images from text descriptions, generate artwork in various styles, create visual content for creative projects, need AI image generation, convert reference images to different styles, or need batch/high-quality output.

## Configuration

The script prioritizes, in order: environment variables (`ARK_API_KEY`, `MODEL_IMAGE_API_KEY`, `MODEL_AGENT_API_KEY`), then base URL env vars (`ARK_BASE_URL`, `MODEL_IMAGE_API_BASE`), then default values. Configure `ARK_API_KEY` (or the model-specific key) for authentication.

## Requirements

Bundled with Encre Agent; requires the Volcengine/Ark API key.
