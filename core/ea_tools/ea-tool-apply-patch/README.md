# Apply Patch

Applies a unified git-style diff to the working tree across multiple files in one call, atomically.

## What it does

A single `apply_patch` tool that applies a unified diff across multiple files in two strictly-ordered phases:

1. **Plan** — pure computation with zero disk writes: parse the patch, resolve every target path, and compute the resulting text of every file in memory. Any failure (unknown file, unplaceable hunk, existing destination) aborts here with a precise per-file report and the working tree is left completely untouched.
2. **Commit** — only when the whole plan is green: write each computed file through the temp + fsync + rename atomic writer, then perform renames and deletions.

## How to use

Call `apply_patch` with a unified diff string. It supports new files, deletions, renames, and hunks. Because planning is pure, a failed patch leaves no partial state — you can safely retry after correcting the diff.

## Configuration

None required.

## Requirements

Bundled with Encre Agent; no extra setup.
