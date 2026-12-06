# Git

Runs Git CLI commands against a local repository to inspect history, manage branches, stage and commit changes, or sync with remotes.

## What it does

A single `git` tool wrapping the Git CLI:

- **status / diff / log** — inspect the working tree, changes, and history.
- **branch / checkout** — manage and switch branches.
- **add / commit / stash** — stage, commit, and stash changes.
- **push / pull** — sync with remotes.
- **clone** — clone a repository.

Pass raw subcommand flags via `args`; specify `repo_path` when operating outside the working directory. Commands run under a 120-second timeout, so long clones or pushes may be killed. Destructive operations (force push, reset) are not guarded here — confirm intent before invoking.

## How to use

The agent calls `git` with `action` and the relevant `args` / `repo_path`. It is for routine version-control tasks — not GitHub-specific actions (issues, PRs, releases; use the `github` tool) and not large binary asset history.

## Configuration

None required; the `git` CLI must be installed.

## Requirements

Bundled with Encre Agent; requires the `git` CLI on PATH.
