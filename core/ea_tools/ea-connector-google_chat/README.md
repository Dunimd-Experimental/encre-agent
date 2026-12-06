# Google Chat

Connects Encre Agent to Google Chat (Chat API v1) to send and receive messages.

## What it does

A Google Chat platform adapter that subclasses the base adapter and owns the gateway-side data flow.

- **Inbound:** a Cloud Pub/Sub pull — or an authenticated HTTP callback for no-public-URL deployments — delivers a Chat Events API envelope on a Pub/Sub worker thread. The envelope is parsed, deduplicated, and marshalled onto the asyncio loop, where `handle_message` dispatches to the agent.
- **Outbound:** Chat REST calls use the synchronous `googleapiclient`, so every one is wrapped in `asyncio.to_thread` to keep the event loop responsive.
- The runner authorizes inbound senders, resolves the session key, and relays agent output back through the stream consumer.

## How to use

Enable the Google Chat connector in the gateway config and set up a Google Cloud project with the Chat API and a Pub/Sub subscription (or an HTTP callback for deployments without a public URL). The adapter then handles inbound events and replies over the Chat REST API.

## Configuration

No required environment variables; authentication uses the Google service-account / OAuth credentials configured for the gateway. Optional dependency group `all`: `google-api-python-client>=2.0`, `google-auth>=2.0`, `google-auth-httplib2>=0.1`, `google-auth-oauthlib>=1.0`, `google-cloud-pubsub>=2.0`, `httplib2>=0.20`, `aiohttp>=3.9`.

## Requirements

Bundled with Encre Agent; requires a Google Cloud project with Chat API + Pub/Sub enabled, with the Google client libraries installed on demand.
