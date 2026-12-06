# Telegram

Connects Encre Agent to the Telegram Bot API to automatically handle commands and conversations in channels and direct messages.

## What it does

A full Telegram gateway adapter bridging Telegram's Bot API protocol and Encre's message model.

- **Receive** — long-polling (default) or webhook mode; text, commands, media (photo/video/audio/voice/document/sticker), location/venue pins, and inline-keyboard callbacks mapped to message events.
- **Send** — MarkdownV2 text with automatic 4096-character chunking, Bot API 10.1 rich messages (tables, task-lists, details, math), edit-based and draft streaming, and media upload with automatic fallback.
- **Forum topics** — private DM topics and supergroup forum topics with thread-aware routing, lazy command registration, and config persistence.
- **Group handling** — mention gating, free-response allowlists, ignored threads, unmentioned group chatter, exclusive bot-mention routing, and configurable wake-word patterns.
- **Interactive UI** — inline-keyboard approval prompts, slash-confirm dialogs, clarify (multiple-choice) prompts, paginated model/choice pickers, and gmail-triage action buttons.
- **Resilience** — exponential-backoff reconnect, conflict detection, heartbeat probing for dead sockets, generation-bound progress verification, and connection-pool draining.
- **Network fallback** — DNS-over-HTTPS fallback IP discovery and a hostname-preserving IP-rewrite transport for restricted networks.

## How to use

Enable the Telegram connector in the gateway config and supply a bot token; the adapter then handles inbound updates and outbound replies. Create the bot with [@BotFather](https://core.telegram.org/bots#how-do-i-create-a-bot).

## Configuration

Required environment variable: `TELEGRAM_BOT_TOKEN`. Optional dependency group `all`: `python-telegram-bot>=20.0`, `httpx>=0.27`, `PyYAML>=6.0`. Per-platform extras (via `platforms.telegram.extra` in `config.yaml`) include `disable_link_previews`, `rich_messages`, `rich_drafts`, `dm_topics`, `base_url` (local telegram-bot-api), and `status_indicator`.

## Requirements

Bundled with Encre Agent; the `python-telegram-bot` 22.x+ SDK is installed on demand when the connector is first activated.
