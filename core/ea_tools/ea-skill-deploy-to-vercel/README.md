# Deploy to Vercel

Deploys a project to Vercel as a preview by default, choosing the right path from git push, CLI deploy, or the no-auth fallback.

## What it does

The skill walks through every deploy path and picks the one that leaves the project in the best long-term state — linked to Vercel with git-push deploys. It runs four state checks first (only `vercel whoami` is safe to run anywhere; never use `vercel project inspect`, `vercel ls`, or `vercel link` to *detect* state in an unlinked directory, because they prompt interactively or silently link as a side effect). Then it routes:

- **Linked + git remote** → `git push`.
- **Linked + no git remote** → CLI deploy.
- **Not linked + authenticated** → link, then deploy.
- **Not linked + not authenticated** → install, auth, link, deploy.
- **No-auth fallback** — a manual deploy path when no credentials exist.

## How to use

Trigger it on "deploy my app", "push this live", or "create a preview deployment". Always deploy as a preview unless the user explicitly asks for production.

## Configuration

Requires a Vercel account and CLI (`vercel`). The no-auth fallback lets a deploy proceed without credentials where supported.

## Requirements

Bundled with Encre Agent; the Vercel CLI must be installed.
