# Docker

Covers Docker containers, images, Compose stacks, networking, volumes, debugging, production hardening, and the commands that keep real environments stable.

## What it does

A stateless reference for everyday container work. It provides a quick reference of core commands and a set of mandatory core rules for production-safe images:

- **Pin image versions** (no floating `latest`).
- **Combine `RUN` commands** to reduce layers.
- **Non-root by default** in the container.
- **Set resource limits** (CPU / memory).
- **Configure log rotation.**

It also documents the common image traps and runtime traps that silently break builds and containers (e.g. entrypoint/CMD interaction, signal handling, PID 1 zombie reaping, volume permissions, layer caching).

## How to use

Apply it by default whenever a task touches Docker, Dockerfiles, image builds, Compose, image publishing, networking, volumes, logs, debugging, or production container operations. Read the quick reference and core rules before writing or changing a Dockerfile or Compose file.

## Configuration

None required.

## Requirements

Bundled with Encre Agent; Docker / Docker Compose must be installed on the host to run the commands.
