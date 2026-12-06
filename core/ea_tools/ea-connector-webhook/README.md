# Webhook

Starts a Webhook listener to receive HTTP callbacks from external systems — an inbound HTTP edge for the agent.

## What it does

A generic webhook platform adapter. Where every other adapter wraps a vendor SDK, this one **is the vendor**: it stands up an aiohttp HTTP server, accepts `POST`s from any external system that can speak HTTP (GitHub, GitLab, JIRA, Stripe, Supabase, monitoring stacks, other Encre instances), and turns each accepted event into one agent run. Nothing outside the gateway talks to the Encre Agent Core; this adapter is how a purely programmatic caller gets reasoning without an IM account. The request pipeline enforces ordering: size bounds, signature verification, and deduplication before the event is mapped to a `MessageEvent`.

## How to use

Enable the Webhook connector in the gateway config and point any HTTP-capable system at the listener URL. Each accepted `POST` triggers one agent run.

## Configuration

No required environment variables; the listener host/port is set under `platforms.webhook.extra`. Optional dependency group `all`: `aiohttp>=3.9`.

## Requirements

Bundled with Encre Agent; requires only an external system that can issue HTTP POSTs.
