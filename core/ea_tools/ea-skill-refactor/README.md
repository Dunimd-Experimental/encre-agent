# Refactor

Behavior-preserving code transformation — extract, rename, decouple, and restructure with zero regression.

## What it does

A refactoring mode that transforms code without changing its behavior:

- **Extract** repeated logic into named functions/variables.
- **Rename** symbols to clearer names.
- **Decouple** tightly-bound components.
- **Restructure** files and modules for better organization.

The skill reads the target code fully before touching it — never refactor code you haven't read. Each change is behavior-preserving and verified against the original behavior.

## How to use

Trigger when the user asks to refactor, clean up, or restructure code. If no target is provided, it assumes the specified code. Read the code fully first, then apply the transformation incrementally, keeping the behavior identical at every step.

## Configuration

None required.

## Requirements

Bundled with Encre Agent; no extra setup.
