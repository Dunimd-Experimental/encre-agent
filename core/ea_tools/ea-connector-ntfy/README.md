# Ntfy

Sends notification messages via the ntfy push service.

## What it does

An ntfy platform adapter that maps an ntfy topic onto a bidirectional channel using **no vendor SDK** — only `httpx`, which is already an Encre dependency.

- Inbound messages from the topic are turned into `MessageEvent`s and handed to the agent.
- Outbound agent output is returned as a `SendResult` consumed by the gateway stream consumer.
- A single topic acts as both the subscription and the notification target.

## How to use

Enable the Ntfy connector in the gateway config and set the topic. The adapter then subscribes to that topic and sends notifications to it.

## Configuration

Required environment variable: `NTFY_TOPIC`. Optional dependency group `all`: `httpx>=0.27`.

## Requirements

Bundled with Encre Agent; requires an ntfy server or the public ntfy.sh service.
