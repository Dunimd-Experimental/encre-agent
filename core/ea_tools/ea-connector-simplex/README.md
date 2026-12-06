# SimpleX Chat

Connects Encre Agent to the SimpleX decentralized messaging platform for private, secure communication.

## What it does

A SimpleX Chat platform adapter that connects to a `simplex-chat` daemon running in WebSocket mode.

- Inbound messages arrive over a persistent WebSocket connection; outbound messages use the same WebSocket with JSON text commands.
- The daemon models each conversation as ephemeral, pairwise message queues identified by numeric contact/group IDs rather than long-lived server accounts.
- The adapter ships as an Encre platform plugin: the plugin loader scans it at startup, calls `register(ctx)`, and the platform becomes available to the gateway and message tool through the registry — no edits to core files required.

## How to use

Enable the SimpleX connector in the gateway config and point it at a `simplex-chat` daemon running in WebSocket mode. The adapter then exchanges messages over the persistent WebSocket.

## Configuration

No required environment variables; the daemon address is set in the gateway platform config. Optional dependency group `all`: `websockets>=12.0`, `pillow>=10.0`.

## Requirements

Bundled with Encre Agent; requires a `simplex-chat` daemon running in WebSocket mode.
