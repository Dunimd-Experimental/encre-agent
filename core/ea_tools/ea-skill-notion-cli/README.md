# Notion CLI

Interacts with Notion through the self-documenting `ntn` CLI.

## What it does

The Notion CLI (`ntn`) is self-documenting — run `ntn api --help` for the full syntax. The HTTP method is inferred: `GET` by default, `POST` when a body is present (override with `-X METHOD`). You can:

- Call `ntn api GET` with query parameters.
- Call `ntn api POST` with inline body fields.
- Call `ntn api POST` with a JSON body.
- Write pages and comments in Markdown; comment in Markdown too.

## How to use

Trigger it when the user wants to read or write Notion content. Always look things up before answering — use `ntn` to check the existing state rather than assuming.

## Configuration

None required beyond the Notion CLI being installed and authenticated.

## Requirements

Bundled with Encre Agent; requires the `ntn` CLI installed and authenticated with Notion.
