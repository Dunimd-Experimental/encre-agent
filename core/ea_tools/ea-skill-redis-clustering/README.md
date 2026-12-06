# Redis Clustering

Designs and queries Redis Cluster safely.

## What it does

A skill for Redis Cluster correctness and performance:

- **Hash tags `{}`** force related keys into the same slot, which is required for multi-key operations such as `MGET`, `SDIFF`, `SUNIONSTORE`, transactions, pipelines, and Lua scripts that touch multiple `KEYS` — otherwise the cluster returns a `CROSSSLOT` error.
- **Read replicas** can serve read-heavy workloads (caches, analytics, dashboards) to offload the primary.
- **16384 slots** are computed by hashing the key name (or its hash tag).

## How to use

Trigger it when working with Redis Cluster. For any multi-key command, wrap the shared key prefix in `{}`; for read-heavy patterns, route reads to replicas.

## Configuration

None required.

## Requirements

Bundled with Encre Agent; requires a Redis Cluster deployment.
