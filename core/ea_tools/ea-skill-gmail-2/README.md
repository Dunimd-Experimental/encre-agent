# Gmail

Accesses Gmail through the MorphixAI proxy (`mx_gmail` tool) to read, search, and send mail and manage labels.

## What it does

A Gmail integration built on MorphixAI's managed API proxy. The `mx_gmail` tool gives a single interface over Gmail's API so the agent can:

- View user info and list emails.
- View email details (body, attachments, metadata).
- Search mail by query.
- Send mail.
- List and manage labels.

## How to use

Install the `Encre-morphixai` plugin, set an API key (from `morphix.app/api-keys`) as `MORPHIXAI_API_KEY`, and link your Gmail account at `morphix.app/connections` (or via the `mx_link` tool with `app:gmail`). Then call `mx_gmail` for the needed operation.

## Configuration

Required environment variable: `MORPHIXAI_API_KEY`. Also requires the Encre-morphixai plugin and a linked Gmail connection. (A heading reading "Gmail (Currently Unavailable)" indicates the integration is currently unavailable.)

## Requirements

Bundled with Encre Agent; requires the MorphixAI plugin, an API key, and a linked Gmail account.
