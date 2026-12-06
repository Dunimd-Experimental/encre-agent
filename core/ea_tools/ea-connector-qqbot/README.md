# QQ Bot

Connects Encre Agent to the QQ platform to receive and reply to group and private chat messages in real time.

## What it does

A QQ Bot platform adapter using the official QQ Bot API v2.

- Connects to the QQ Bot WebSocket Gateway for inbound events.
- Uses the REST API (`api.sgroup.qq.com`) for outbound messages and media uploads.
- Handles group and private chat messages and replies in real time.
- Module design is inspired by the Hermes Agent project.

## How to use

Enable the QQ Bot connector in the gateway config and set the app ID and client secret. The WebSocket Gateway then delivers group and private messages, and the adapter replies over the REST API.

## Configuration

Required environment variables: `QQ_APP_ID`, `QQ_CLIENT_SECRET`. Optional dependency group `all`: `aiohttp>=3.9`, `httpx>=0.27`, `cryptography>=41.0`, `qrcode>=7.0`, `pilk>=0.2`.

## Requirements

Bundled with Encre Agent; requires a QQ Bot app registered with the QQ platform.
