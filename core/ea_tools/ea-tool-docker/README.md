# Docker

Runs Docker CLI commands to build, run, inspect, or tear down containers and images, including compose orchestration.

## What it does

A single `docker` tool wrapping the Docker CLI:

- **ps / logs / inspect** — list and inspect running containers and their logs.
- **run / stop / rm** — create, stop, and remove containers.
- **build / pull / push / rmi** — build, pull, push, and remove images.
- **compose** — orchestrate multi-container apps (`compose up` / `down`).

Pass flags verbatim through `options` and target a container/image with `image_or_container`. Destructive operations (`rm`, `rmi`, `stop`, `compose down`) are flagged destructive. Commands run under a 300-second timeout, so heavy builds or pulls may be killed.

## How to use

The agent calls `docker` with `action` and the relevant `image_or_container` / `options`. It is for local container workflows — not Kubernetes orchestration, remote registry browsing, or long-running service logs (use a dedicated k8s/SSH tool).

## Configuration

None required; the `docker` CLI must be installed and the daemon reachable.

## Requirements

Bundled with Encre Agent; requires the Docker CLI and a running Docker daemon.
