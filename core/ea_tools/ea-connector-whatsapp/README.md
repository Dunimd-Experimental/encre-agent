# WhatsApp

Connects Encre Agent to the WhatsApp Business API to handle customer messages and conversations.

## What it does

A WhatsApp platform adapter. WhatsApp integration is more complex than Telegram or Discord because there is no official bot API for personal accounts, the Business API requires Meta Business verification, and most solutions use web-based automation. The adapter therefore supports multiple backends through a **bridge pattern** with a generic interface:

1. **WhatsApp Business API** — the official business API (requires Meta verification), for customer messages and conversations.
2. **whatsapp-web.js** — via a Node.js subprocess, for personal accounts.
3. **Baileys** — via a Node.js subprocess, an alternative for personal accounts.

The bridge picks the backend at runtime and maps inbound messages to the shared `MessageEvent` model, with agent replies sent back through the selected backend.

## How to use

Enable the WhatsApp connector in the gateway config and choose a backend. For the Business API, complete Meta Business verification; for personal accounts, run the chosen Node.js backend (whatsapp-web.js or Baileys).

## Configuration

Required environment variable: `WHATSAPP_ENABLED`. Optional dependency group `all`: `psutil>=5.9`.

## Requirements

Bundled with Encre Agent; requires either a Meta-verified WhatsApp Business API account or a Node.js runtime for the web.js / Baileys backend.
