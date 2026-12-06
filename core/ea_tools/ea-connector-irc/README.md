# IRC

Connects Encre Agent to IRC channels and private messages.

## What it does

An IRC platform adapter that is **dependency-free**: the IRC protocol is implemented directly on top of Python's standard-library asyncio sockets, so no third-party IRC client is required. It speaks RFC 1459 style messages over a single TCP (optionally TLS) socket.

- **Inbound:** the receive loop reads CRLF-delimited protocol lines, answers `PING` with `PONG`, watches for the `001 RPL_WELCOME` reply that completes registration, and routes `PRIVMSG` traffic into a `MessageEvent` addressed to either the channel name or the sender's nick.
- **Outbound:** agent text is stripped of markdown, split by byte count to respect the IRC line limit, and sent as separate `PRIVMSG`s paced to stay clear of server flood limits.

## How to use

Enable the IRC connector in the gateway config and set the server host/port (and optionally TLS). The adapter then joins channels and handles private messages.

## Configuration

None required beyond the gateway platform config (`platforms.irc.extra`: host, port, nick, TLS). No extra optional dependencies.

## Requirements

Bundled with Encre Agent; stdlib-only, no extra pip dependencies.
