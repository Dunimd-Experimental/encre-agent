# Hook Analyzer

Video first-three-seconds hook analysis: extracts the first-three-seconds segment data from breakdown results to provide structured context for hook-appeal evaluation.

## What it does

The skill runs `scripts/analyze_hook_segments.py` against a video-breakdown JSON (from a file or stdin) and extracts the segments that fall within the first three seconds. The output includes the first-three-seconds segment count, total duration, and detailed per-segment information (visual content description, keyframe image URLs, camera movement info). That structured context feeds a subsequent LLM scoring pass across five dimensions.

## How to use

Trigger it for short-video optimization (evaluate the appeal of the opening to improve 3-second retention), creative review (quantitatively analyze hook quality across 5 dimensions), or competitive benchmarking (compare hook strategies across video openings). First use the video-breakdown skill to process the video and get segment results, then either pass the breakdown JSON file to the script or pipe JSON via stdin.

## Configuration

None required beyond the video-breakdown JSON input.

## Requirements

Bundled with Encre Agent; requires the video-breakdown skill to produce segment results, and Python to run the script.
