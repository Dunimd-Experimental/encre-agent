# Line

Connects Encre Agent to the LINE Messaging API to handle friend and group chat messages.

## What it does

A LINE Messaging API platform adapter — a bundled platform plugin that runs an aiohttp webhook server.

- Accepts LINE webhook events (signature-verified) delivered by LINE to the local webhook server.
- Relays messages to/from the agent via the standard `BasePlatformAdapter` interface.
- Outbound replies are sent back through the LINE Messaging API.

## How to use

Enable the Line connector in the gateway config and supply the channel access token and channel secret. LINE delivers events to the webhook server, which verifies the signature and hands messages to the agent.

## Configuration

Required environment variables: `LINE_CHANNEL_ACCESS_TOKEN`, `LINE_CHANNEL_SECRET`. Optional dependency group `all`: `aiohttp>=3.9`.

## Requirements

Bundled with Encre Agent; requires a LINE Messaging API channel. `aiohttp` is installed on demand.
