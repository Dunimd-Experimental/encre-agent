# Vercel CLI with Tokens

Deploys and manages Vercel projects using token authentication instead of interactive login.

## What it does

A Vercel deployment skill that uses **token auth** (never `vercel login`) so it works non-interactively in scripts and agents. It locates the token from the environment, locates the project and team, then runs the CLI to deploy projects, manage environment variables, inspect deployments, and configure domains.

## How to use

Trigger it when the user wants to deploy or manage a Vercel project. **Step 1:** locate the token — read `VERCEL_TOKEN` from the environment, never from the shell (to keep it out of shell history). **Step 2:** locate the project and team. Then run the CLI setup, deploy the project (quick deploy with the project id), and manage env vars / inspection / domains as requested. This is a non-interactive-only workflow.

## Configuration

Requires the `VERCEL_TOKEN` environment variable (or equivalent configured credential); project/team are resolved from the CLI config.

## Requirements

Bundled with Encre Agent; the Vercel CLI must be available.
