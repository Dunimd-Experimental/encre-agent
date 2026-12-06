# LSP

Gives the agent symbol-accurate code intelligence via the Language Server Protocol.

## What it does

A single `lsp` tool that wraps the process-wide LSP manager to provide code intelligence rather than raw text matching. Actions:

- **go_to_definition** — jump to the definition of a symbol.
- **find_references** — list all references of a symbol.
- **hover** — hover info / type documentation at a position.
- **diagnostics** — the language server's current diagnostics.
- **document_symbols** — the document's symbol tree.
- **initialize** — initialize the LSP server for a workspace path.
- **shutdown** — shut down the language server.

It requires the LSP server for the file's language to be initialized for the workspace.

## How to use

Call `initialize` with the workspace path once before querying files in that workspace, then issue `go_to_definition` / `find_references` / `hover` / `diagnostics` / `document_symbols` with a `file` and a 0-based `line`/`character`. Check the editor's coordinate system — LSP positions are 0-based. Use `grep` instead for plain text search: it is faster and needs no language server.

## Configuration

None required; the appropriate LSP server must be available for the file's language.

## Requirements

Bundled with Encre Agent; the LSP server for the target language must be installed.
