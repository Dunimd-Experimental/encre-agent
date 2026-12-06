# PR to Video

Turns a GitHub pull request into a code-change explainer video.

## What it does

A video-production skill whose input is a **code change** (not a URL capture). It builds an explainer video from the PR's diff and files, showing only contributor avatars rather than screen recordings.

- **Step 1 (ingest):** run `gh` for the PR, then a paginated `gh api` files list (avoids the ~100-file truncation); writes `capture/pr.json` and `capture/diff.patch`; fails fast on missing `gh` auth, PR not found, or a private repo.
- **Offline transform:** produces `capture/extracted/{tokens.json, visible-text.txt, people.json}` and downloads contributor avatars to `assets/<login>.png`.
- **Steps 0/3/6 are user-gated** (setup, fill plan, verify+render); **Step 5** uses a bounded frame-worker pool with one sub-agent per frame.

Work happens in a resolved external `PROJECT_DIR` — never the caller's repo by default. This is not `/product-launch-video` or `/faceless-explainer`.

## How to use

Trigger it when the user wants an explainer video for a GitHub PR. Work through the pipeline steps in order, pausing at the user gates.

## Configuration

None required beyond `gh` authentication.

## Requirements

Bundled with Encre Agent; requires the GitHub CLI (`gh`) authenticated with access to the PR.
