# Remotion to HyperFrames

Ports an existing Remotion (React) composition's source to a HyperFrames HTML composition.

## What it does

Translates Remotion (React-based) video compositions into HyperFrames (HTML + GSAP) compositions. Most Remotion idioms have direct HyperFrames equivalents, so the translation is mechanical for ~80% of typical compositions. The skill encodes the mapping and guards against the lossy 20% by refusing to translate patterns that don't fit HyperFrames' seek-driven model, recommending the runtime interop pattern from PR #214 instead.

It ships with a **tiered test corpus** (T1–T4, 4 fixtures) that grades translations against measured SSIM thresholds. Don't translate without running the eval — a translation that "looks right" but renders 0.05 SSIM lower than the validated baseline is silently wrong.

## How to use

Trigger **only** on an explicit ask to port/convert/migrate/translate a Remotion source — one-way, Remotion-only. A passing Remotion mention, reference-only code, or "make something like my Remotion video" is a fresh build (`/general-video`); unclear → `/hyperframes`. Workflow: lint the source → plan the translation → generate the HF composition → validate (render the Remotion baseline after `npm install` in the fixture, then the HF translation, and compare SSIM).

## Configuration

None required.

## Requirements

Bundled with Encre Agent; requires the Remotion source fixture and a HyperFrames environment for validation.
