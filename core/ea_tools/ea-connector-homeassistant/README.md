# Home Assistant

Treats a Home Assistant instance as a bidirectional local-device channel rather than a chat surface.

## What it does

Device state changes are watched as events and turned into agent input, and agent output is delivered back as a persistent notification. The two directions use different transports on purpose, because they have different contention profiles.

- **Inbound:** the adapter holds a single WebSocket to `/api/websocket`, authenticates with a long-lived access token, and subscribes to `state_changed` events. Every event is funneled through `_handle_ha_event`, which applies an allow-list of domains and entities, a deny-list, and a per-entity cooldown before mapping the change onto a `MessageEvent`.
- Filtering happens because a busy home reports hundreds of state changes a minute — passing all of them to the agent would turn a presence sensor into a conversation spawner.

## How to use

Enable the Home Assistant connector in the gateway config and set the long-lived access token. The adapter then watches device state and routes relevant changes to the agent.

## Configuration

Required environment variable: `HASS_TOKEN` (long-lived access token from the Home Assistant profile). Optional dependency group `all`: `aiohttp>=3.9`.

## Requirements

Bundled with Encre Agent; requires a reachable Home Assistant instance with a long-lived access token.
