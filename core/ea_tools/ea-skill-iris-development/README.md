# Iris: Redis Agent Memory

Integrates with the Iris Redis Agent Memory (RAM) data plane on Redis Cloud — recording session events for an AI agent, creating or searching long-term memories, configuring a memory store, or tuning background memory promotion.

## What it does

Redis Agent Memory exposes a REST/JSON data-plane API with **two memory tiers**: session memory (events) and long-term memory (durable facts). A background **promotion** worker — managed by Redis Cloud — extracts durable facts from session events and writes them into long-term memory. The skill organizes the integration into prioritized rule categories:

- **Setup & Cloud Service (HIGH)** — configure the store.
- **Session Memory / Events (HIGH)** — record agent session events.
- **Long-Term Memory (HIGH)** — create and search durable memories.
- **Memory Promotion (MEDIUM)** — tune the background promotion.

Code examples use the official `redis-agent-memory` (Python) and `@redis-iris/agent-memory` (TypeScript) SDKs.

## How to use

Trigger it when an agent needs persistent memory on Redis Cloud. Follow the rule categories by priority, using the official SDK for your language.

## Configuration

Requires Redis Cloud credentials and the Redis Agent Memory store/endpoint.

## Requirements

Bundled with Encre Agent; a Redis Cloud instance with Agent Memory enabled and the official SDK installed.
