# BlueBubbles

Connects Encre Agent to Apple iMessage by speaking to a locally hosted BlueBubbles server.

## What it does

Bridges iMessage onto the Encre gateway through the BlueBubbles HTTP server that the operator has installed on a Mac with Messages running.

- The adapter never talks to Apple directly — iMessage is not reachable from a Linux box, so everything flows through BlueBubbles.
- Handles the payload inconsistencies that matter: field names vary by server version (`chatGuid` vs `chat_guid`), the record may live under `data`, `data[0]`, `message`, or the top level, and attachment bytes only ever travel over the REST API — never over the webhook.
- Inbound messages are mapped to the shared message model; outbound agent replies are sent back through the BlueBubbles REST API.

## How to use

Enable the BlueBubbles connector in the gateway config and point it at your BlueBubbles server URL and password. The adapter then sends and receives iMessage through that server.

## Configuration

Required environment variables: `BLUEBUBBLES_URL`, `BLUEBUBBLES_PASSWORD`. Optional dependency group `all`: `aiohttp>=3.9`, `httpx>=0.27`.

## Requirements

Bundled with Encre Agent; requires a running BlueBubbles server on a Mac with Messages. `aiohttp` / `httpx` are installed on demand when the connector is activated.
