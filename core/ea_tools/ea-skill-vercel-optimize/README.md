# Vercel Optimize

Runs an observability-first audit of Vercel cost and performance, then produces ranked recommendations.

## What it does

A Vercel optimization skill that starts from observability, not guesses. It collects, scans, and merges signals into `signals.json`, stops on blockers (e.g. a `--team` scope check), gates candidate fixes by asking the user for the audit scope, then produces **ranked recommendations** grounded in verified files and version-aware documentation. It targets Next.js, SvelteKit, Nuxt, and a limited set of Astro projects.

## How to use

Trigger it when the user wants to reduce Vercel cost or improve performance. Run the collect → scan → merge → gate → recommend pipeline, and follow `doctrine.md` for the methodology. Never put tokens in shell commands — always read credentials from the environment.

## Configuration

Requires Vercel credentials (via env, never inline in shell); the audit scope is confirmed with the user before recommendations are made.

## Requirements

Bundled with Encre Agent; requires Vercel project access and the relevant framework toolchain.
