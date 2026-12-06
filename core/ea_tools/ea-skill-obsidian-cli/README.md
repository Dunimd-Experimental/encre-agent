# Obsidian CLI

Interacts with a running Obsidian instance via the `obsidian` CLI.

## What it does

The `obsidian` CLI talks to an already-open Obsidian instance (it must be running). It can read, create, search, and manage notes, tasks, and properties; and for plugin/theme development it can reload plugins, run JavaScript, capture errors, take screenshots, and inspect the DOM.

- `obsidian help` is always up to date; docs live at `help.obsidian.md/cli`.
- Multiline content uses `\n` for newline and `\t` for tab.
- File targeting and vault targeting let you scope operations.

## How to use

Trigger it when the user wants to work with their Obsidian vault programmatically or develop a plugin/theme. Ensure Obsidian is open, then run the CLI commands.

## Configuration

None required beyond the `obsidian` CLI being installed and Obsidian running.

## Requirements

Bundled with Encre Agent; requires the `obsidian` CLI and a running Obsidian instance.
