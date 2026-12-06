# Mattermost

Integrates a Mattermost team collaboration platform to listen to and send channel messages.

## What it does

A Mattermost gateway adapter that connects to a self-hosted (or cloud) Mattermost instance via its REST API (v4) and WebSocket for real-time events. No external Mattermost library is required — it uses `aiohttp`, which is already an Encre dependency.

- Inbound events arrive over the WebSocket and are mapped to the shared message model.
- Outbound replies are sent via the REST API.
- A home channel can be designated for cron/notification delivery.

## How to use

Enable the Mattermost connector in the gateway config and set the server URL and bot/personal-access token. The adapter then listens on channels and sends replies back.

## Configuration

Required environment variables: `MATTERMOST_URL` (e.g. `https://mm.example.com`), `MATTERMOST_TOKEN` (bot token or personal-access token). Supporting variables: `MATTERMOST_ALLOWED_USERS` (comma-separated user IDs), `MATTERMOST_HOME_CHANNEL` (channel ID for cron/notification delivery). Optional dependency group `all`: `aiohttp>=3.9`.

## Requirements

Bundled with Encre Agent; requires a Mattermost instance and a bot/personal access token.
