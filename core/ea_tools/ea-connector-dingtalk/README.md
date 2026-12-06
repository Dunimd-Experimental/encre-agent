# DingTalk

Connects Encre Agent to a DingTalk custom bot to send work notifications and group messages, and to receive messages in real time.

## What it does

A DingTalk platform adapter using **Stream Mode**: it uses the `dingtalk-stream` SDK (≥0.20) for real-time message reception without webhooks.

- Responses are sent via DingTalk's session webhook in markdown format.
- Supports text, images, audio, video, rich text, files, and group @mentions.
- Inbound messages are mapped to the shared message model; outbound replies are delivered through the session webhook.

## How to use

Enable the DingTalk connector in the gateway config and provide the app client ID and secret. The Stream Mode connection then delivers inbound messages and the adapter replies through the session webhook.

## Configuration

Required environment variables: `DINGTALK_CLIENT_ID`, `DINGTALK_CLIENT_SECRET`. Optional dependency group `all`: `dingtalk-stream>=0.20`, `alibabacloud-dingtalk>=1.0`, `alibabacloud-tea-openapi>=0.4`, `alibabacloud-tea-util>=0.3`, `httpx>=0.27`.

## Requirements

Bundled with Encre Agent; install with `pip install "dingtalk-stream>=0.20" httpx`.
