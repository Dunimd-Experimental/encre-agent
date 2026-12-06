# Email

Lets users interact with Encre by sending and receiving email.

## What it does

An email gateway adapter. It uses **IMAP to receive mail** and **SMTP to send replies**, so the agent can read and answer email conversations. The module also contains sender-authentication checks (SPF / DKIM / DMARC) that protect the allowlist from a spoofable `From:` header, plus a standalone delivery helper and the platform-registry glue used when the adapter runs as a bundled plugin.

## How to use

Enable the Email connector in the gateway config and set the mailbox credentials and server hosts. The adapter polls the mailbox on an interval, routes inbound messages to the agent, and sends replies back over SMTP.

## Configuration

Required environment variables: `EMAIL_ADDRESS`, `EMAIL_PASSWORD`, `EMAIL_SMTP_HOST`. Supporting variables: `EMAIL_IMAP_HOST` (e.g. `imap.gmail.com`), `EMAIL_IMAP_PORT` (default 993), `EMAIL_SMTP_PORT` (default 587), `EMAIL_POLL_INTERVAL` (seconds between mailbox checks, default 15), `EMAIL_ALLOWED_USERS` (comma-separated list of allowed sender addresses).

## Requirements

Bundled with Encre Agent; uses only the stdlib `imaplib` / `smtplib` / `email` modules, no extra pip dependencies.
