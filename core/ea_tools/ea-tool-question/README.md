# Question

Asks the user for clarification, a decision, or missing information; the conversation pauses until the user answers.

## What it does

A single `question` tool that pauses the turn to collect input from the user instead of guessing:

- **Clarify** — when the user's request is ambiguous, incomplete, or has multiple valid interpretations.
- **Confirm** — when a destructive action needs explicit confirmation.
- **Missing input** — when required input (credentials, file path, preference) is absent.

Options are rendered as clickable buttons when the choice set is small and known; multiple related questions can be batched via the `questions` array so the user answers all at once; a `details` field explains *why* the question is being asked.

## How to use

The agent calls `question` only when it is genuinely blocked — not for open-ended exploration where guessing and iterating is cheaper than a round-trip to the user, and not for low-value questions that would frustrate the user. Provide options whenever the choice set is small and known.

## Configuration

None required.

## Requirements

Bundled with Encre Agent; no extra setup.
