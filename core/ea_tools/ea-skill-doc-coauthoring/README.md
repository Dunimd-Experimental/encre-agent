# Doc Coauthoring

Co-authors a substantial document with the user through three structured stages.

## What it does

A guided co-authoring process across three stages:

1. **Context Gathering** — understand the audience, goal, and constraints before drafting.
2. **Refinement and Structure** — build the outline and iterate on the draft with the user.
3. **Reader Testing** — validate that the document lands with a reader before finalizing.

- **When to use:** documentation, proposals, tech specs, PRDs, design docs, RFCs, decision docs, or any substantial writing with real stakes.
- **When not to use:** API refs / READMEs / changelogs / tutorials derived from source (use `write-docs`), polishing an existing draft (use `writing-guidelines`), short internal messages (use `internal-comms`), or emails/newsletters (use `newsletter-generation`).

## How to use

Trigger on a substantial writing request. Use `file_write` to create the draft, then iterate through the stages with the user before finalizing.

## Configuration

None required.

## Requirements

Bundled with Encre Agent; no extra setup.
