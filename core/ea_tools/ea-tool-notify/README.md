# Notify

Pushes a message somewhere outside the current chat turn via webhook, Slack, Discord, or a native desktop toast.

## What it does

A `notify` tool with four delivery backends selected by `action`:

- **webhook** — POST to a generic incoming webhook URL.
- **slack** — send to a Slack incoming-webhook URL.
- **discord** — send to a Discord webhook URL.
- **desktop** — show a native desktop toast.

Use it to surface progress on long-running work to the user, alert a monitoring channel when a job finishes or fails, or ping a chat webhook as part of an automation.

## How to use

Call `notify` with the `action` and the relevant target (`webhook_url`, message). For Slack/Discord pass the incoming-webhook URL in `webhook_url`; keep messages concise (chat clients truncate long text). For questions that need an answer, use the `question` tool instead.

## Configuration

Optional dependency group `all`: `plyer>=2.1` (for desktop toasts). Webhooks that need auth must include credentials in the headers or URL.

## Requirements

Bundled with Encre Agent; desktop notifications on Linux need `libnotify-bin` installed.
