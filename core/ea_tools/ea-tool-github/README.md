# GitHub

Interacts with the GitHub and GitLab REST APIs to manage issues, pull/merge requests, repositories, releases, gists, and CI Actions runs.

## What it does

A single `github` tool with two provider entry points:

- **github** — GitHub REST: issues (list/create/search), PRs (open/merge/review), repositories, releases, gists, and Actions workflow dispatches.
- **gitlab** — GitLab REST: the equivalent merge-request / issue / repository operations.

Prefer `GITHUB_TOKEN`/`GITLAB_TOKEN` env vars over passing `token`. Cap `per_page` (max 100) to keep responses small. Most repo-scoped actions require `repo` as `owner/repo`. Requests time out after 60 seconds and provider rate limits apply.

## How to use

The agent calls `github` with `provider`, `action`, and the relevant parameters. It is for any provider-level operation — not local git commands (commit, push, branch; use the `git` tool) and not in-depth file diffs already covered by `git`.

## Configuration

Requires `GITHUB_TOKEN` or `GITLAB_TOKEN` (env var preferred). Optional dependency: `requests>=2.31`.

## Requirements

Bundled with Encre Agent; requires an API token for the target provider.
