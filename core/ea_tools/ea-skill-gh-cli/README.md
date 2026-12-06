# GitHub CLI (gh)

A comprehensive reference guide for the GitHub CLI — repositories, issues, pull requests, Actions, projects, releases, and more command-line operations for seamless GitHub integration.

## What it does

A reference guide covering `gh` authentication, configuration, and command groups.

- **Authentication** — interactive login, token login, status, account switching, git credential helper setup, and token viewing.
- **Configuration** — environment variables (`GH_TOKEN`, `GH_HOST`, `GH_REPO`, `GH_PROMPT_DISABLED`, `GH_EDITOR`, `GH_TIMEOUT`) and flags (`--repo`, `--jq`, `--json`, `--template`, `--paginate`, `--timeout`).
- **Repositories / issues / PRs / Actions / projects / releases** — the command surface for each.

## How to use

Trigger it for GitHub CLI operations. Prerequisites: install `gh` (`brew install gh`, `winget install --id GitHub.cli`, etc.). Use the guide to pick the exact command and flags for the task, and use `--json`/`--jq` for scripted output.

## Configuration

Set `GH_TOKEN` (and optionally `GH_HOST`/`GH_REPO`) in the environment; authenticate once with `gh auth login`.

## Requirements

Bundled with Encre Agent; requires the `gh` CLI installed.
