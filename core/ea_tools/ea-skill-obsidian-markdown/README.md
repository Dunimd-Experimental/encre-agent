# Obsidian Markdown

Creates and edits Obsidian Flavored Markdown — wikilinks, embeds, callouts, properties, tags, and LaTeX math.

## What it does

Obsidian Flavored Markdown extends standard Markdown with vault-aware syntax:

1. Add frontmatter **properties** (title, tags, aliases).
2. Write content in standard Markdown plus Obsidian syntax.
3. Link notes with **wikilinks** `[[Note]]`, or standard links for external URLs.
4. **Embed** notes/files with `![[embed]]`.
5. Use **callouts** `> [!type]` for styled asides.
6. Verify it renders correctly in reading view.

You can attach a block ID by appending `^block-id` to a paragraph. Detailed references live in `PROPERTIES.md`, `EMBEDS.md`, and `CALLOUTS.md`.

## How to use

Trigger it when the user wants to create or edit notes in an Obsidian vault. Follow the workflow above, choosing the right syntax for each element.

## Configuration

None required.

## Requirements

Bundled with Encre Agent; requires Obsidian to render the notes.
