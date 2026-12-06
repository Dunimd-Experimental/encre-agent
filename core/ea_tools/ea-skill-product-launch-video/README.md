# Product Launch Video

Turns a URL, script, or brief into a launch/promo video.

## What it does

A video-production skill for promotional launch content: SaaS promos, feature reveals, product demos, app/company launches, and site tours. It captures the product surface (Step 1), then builds the launch video frame by frame.

- **Step 1 (capture):** captures the source material for the promo.
- **Steps 0/3/6 are user-gated** — setup, fill plan, and verify+render require the user's explicit go-ahead.
- **Step 5** runs one sub-agent per frame.

The output is a launch/promo video assembled from the captured material and the script/brief.

## How to use

Trigger it when the user wants a launch or promo video from a URL, script, or brief. Follow the pipeline in order and pause at each user gate.

## Configuration

None required beyond the source URL/script/brief.

## Requirements

Bundled with Encre Agent; requires the capture and render toolchain (HyperFrames + FFmpeg).
