# Raft

Connects Encre Agent to the Raft distributed communication network to handle inter-node messages.

## What it does

A Raft chat protocol adapter. Unlike the REST-style adapters, this one runs a **local server** rather than a client.

- `connect()` binds an aiohttp application on `platforms.raft.extra.host:port` (default `127.0.0.1:0`, so the OS picks a free port).
- The server exposes four routes that handle inter-node messages.
- Inbound requests become `MessageEvent`s; outbound agent output is returned as a `SendResult` consumed by the gateway stream consumer.

## How to use

Enable the Raft connector in the gateway config and set the host/port (and peer addresses) under `platforms.raft.extra`. The adapter then serves the local endpoint and relays messages between nodes.

## Configuration

No required environment variables; host/port and peers are configured via `platforms.raft.extra`. Optional dependency group `all`: `aiohttp>=3.9`.

## Requirements

Bundled with Encre Agent; requires a running Raft network to exchange messages with.
