# SMS (Twilio)

Connects Encre Agent to an SMS provider API (Twilio) to send and receive SMS notifications.

## What it does

An SMS platform adapter that holds **no persistent outbound connection**: outbound delivery is a REST call to the Twilio Messages resource, and inbound delivery is an HTTP `POST` that Twilio pushes to a webhook server this adapter hosts on a local port. `connect()` therefore starts an HTTP server rather than opening a socket to a vendor.

- **Inbound:** a Twilio `POST` to `/webhooks/twilio` is bounded by size, HMAC-verified, echo-suppressed, and mapped onto a `MessageEvent` whose chat id and user id are both the sender's E.164 number — that identity choice gives each distinct caller its own session key and agent session. The event is handed to `handle_message` on a tracked background task so the Twilio handshake is acknowledged before the agent turn begins.
- **Replies:** markdown is downgraded to plaintext, the text is chunked to the segment budget, and every chunk is posted to Twilio separately.

## How to use

Enable the SMS connector in the gateway config and set the Twilio credentials and sending number. The adapter hosts the inbound webhook and sends replies via the Messages resource.

## Configuration

Required environment variables: `TWILIO_ACCOUNT_SID`, `TWILIO_AUTH_TOKEN`, `TWILIO_PHONE_NUMBER`. Optional dependency group `all`: `aiohttp>=3.9`.

## Requirements

Bundled with Encre Agent; requires a Twilio account with a messaging-capable phone number.
