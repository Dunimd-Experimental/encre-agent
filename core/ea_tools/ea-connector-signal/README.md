# Signal

Connects Encre Agent to the Signal messaging service to send and receive encrypted messages via REST API.

## What it does

A Signal messenger adapter. Encre does not speak the Signal protocol itself: a separate `signal-cli` process runs in HTTP mode (`signal-cli daemon --http 127.0.0.1:8080`) and this adapter talks to it over two HTTP surfaces.

- One surface for sending, one for receiving.
- Signal messages are mapped to the shared `MessageEvent` model.
- Agent replies are relayed back through `signal-cli`.

## How to use

Enable the Signal connector in the gateway config, start `signal-cli` in HTTP mode, and set the HTTP URL and account number. The adapter then sends and receives encrypted messages through `signal-cli`.

## Configuration

Required environment variables: `SIGNAL_HTTP_URL` (e.g. `http://127.0.0.1:8080`), `SIGNAL_ACCOUNT` (the registered Signal account). Optional dependency group `all`: `httpx>=0.27`.

## Requirements

Bundled with Encre Agent; requires the `signal-cli` daemon running in HTTP mode with a registered account.
