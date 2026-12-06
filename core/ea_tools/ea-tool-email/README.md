# Email

Sends and reads emails via SMTP/IMAP, with optional attachment handling.

## What it does

A single `email` tool with four actions:

- **send** — compose and send a message (to/cc/bcc, subject, body, attachments).
- **read** — read inbox messages.
- **search** — search for specific emails by sender/subject/date criteria.
- **list_folders** — list the available mailbox folders.

All network operations (SMTP, IMAP) run in a thread executor so the synchronous `smtplib` / `imaplib` calls never block the asyncio event loop.

## How to use

The agent calls `email` with `action` and the relevant parameters (server, credentials, recipients, etc.). Use it to send notifications or reports, read the inbox, or search for specific messages. Not for chat/messaging platforms — those use the gateway connectors.

## Configuration

Requires SMTP/IMAP server and credentials (typically from the gateway config or environment); optional attachment handling is built in.

## Requirements

Bundled with Encre Agent; uses stdlib `smtplib`/`imaplib`. Optional dependency group `all`: `aiosmtplib>=3`, `aioimaplib>=1`.
