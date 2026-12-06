# WeCom (Enterprise WeChat)

Enables WeCom internal message notifications and collaboration by binding the bot via QR code.

## What it does

The WebSocket half of Encre's WeCom support, for WeCom AI Bots. A WeCom AI Bot reaches the adapter over a persistent WebSocket rather than being called back, so the adapter owns both directions of the wire:

- **Authenticates** with `aibot_subscribe` and maintains the socket with a heartbeat loop.
- **Receives** inbound `aibot_msg_callback` events (image, file, voice, video), downloading attachments best-effort and caching them as local paths so the agent can read them.
- **Sends** agent output with `aibot_send_msg` or a reply frame bound to an inbound `req_id`.
- **Uploads** outbound attachments through the `aibot_upload_media_init` / `_chunk` / `_finish` sequence.

A callback-mode sibling in `wecom.callback_adapter` covers self-built apps and shares no code with this module.

## How to use

Enable the WeCom connector in the gateway config, provide the bot ID and secret, and scan the QR code with WeCom to bind the bot. The adapter then subscribes and relays messages both ways.

## Configuration

Required environment variables: `WECOM_BOT_ID`, `WECOM_SECRET`. Optional dependency group `all`: `aiohttp>=3.9`, `httpx>=0.27`, `qrcode>=7.0`, `cryptography>=41.0`, `defusedxml>=0.7`.

## Requirements

Bundled with Encre Agent; requires a WeCom AI Bot (or a self-built app using the callback-mode sibling).
