# Bootstrap

Runs a conversational onboarding process that ends with a tight `SOUL.md` defining the user's AI partner.

## What it does

An adaptive, conversational onboarding skill. It runs 5–8 rounds across 4 phases (each 1–3 rounds) to extract who the user is and what they need, then generates a focused `SOUL.md`:

- **Adaptive** — phases can be skipped or merged when the user volunteers information early.
- **Extraction** — a tracker records what has been learned so nothing is re-asked.
- **Generation** — produces a tight identity file (not a sprawling one) from the gathered context.

Ground rules, the extraction tracker, and the generation step are documented in the skill; detailed phase guidance lives in `references/conversation-guide.md`.

## How to use

Trigger it when a new user or a new workspace needs an agent identity. Start the onboarding conversation, let it adapt to volunteered answers, and finish with the generated `SOUL.md`.

## Configuration

None required.

## Requirements

Bundled with Encre Agent; no extra setup.
