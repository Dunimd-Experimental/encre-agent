# Report Generator

Video analysis report generation — integrates breakdown data and (optional) hook analysis results into a professional Markdown report.

## What it does

A single script (`python scripts/generate_report.py <breakdown_json> [hook_analysis_json]`) that produces a complete Markdown report with:

- Basic video information.
- First-three-seconds hook analysis (from the hook-analysis JSON).
- Segment overview table.
- BGM analysis.
- Scene analysis.
- Platform recommendations.

It runs in full-report mode (breakdown + hook analysis) or breakdown-only mode (no hook analysis), and saves the report to a file.

## How to use

Trigger for video analysis delivery (generate complete video analysis documentation for clients or teams), creative review (structured video content review reports), or competitive reports (batch-generate competitor video analysis reports). Prepare the breakdown and hook-analysis JSON files, run the script, then save the output.

## Configuration

None required.

## Requirements

Bundled with Encre Agent; requires the breakdown JSON (and optionally the hook-analysis JSON) from the `video-breakdown-skill` / `hook-analyzer-skill` output.
