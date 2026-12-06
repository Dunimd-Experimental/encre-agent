# Generate Image

Generates, edits, and varies images with the active backend's image model.

## What it does

Three tools, each mapping to a distinct image operation:

- **generate_image** — create one or more images from a text prompt using the active backend's image-generation model (DALL-E-compatible). For original artwork, illustrations, or visual assets from a description; prefer it over diagram tools for photorealistic or painterly output.
- **edit_image** — edit an existing image with a text prompt, optionally constrained to the area revealed by a mask. For inpainting part of an image while preserving the rest; not for full-image regeneration (use `generate_image`) or whole-image variations (use `image_variation`).
- **image_variation** — generate alternative variations of a source image, keeping the subject but altering details, without a text prompt. Distinct from `edit_image`, which targets a specific region.

## How to use

The agent calls the appropriate tool for the task:

- `generate_image` — `prompt` (include style, subject, composition, mood), `n`, `size`.
- `edit_image` — `image`, `prompt`, `mask` (fully transparent pixels mark the editable region; describe the result, not the original).
- `image_variation` — `image`, `n`, `size` (PNG source with a square aspect ratio is most compatible).

The active backend must implement the corresponding operation (`create_image`, `edit_image`, `create_image_variation`) — not all providers support every one.

## Configuration

Optional dependency: `requests>=2.31` (extra `all`). The specific image backend and model are configured by the active Encre Agent provider.

## Requirements

Bundled with Encre Agent; backend-dependent.
