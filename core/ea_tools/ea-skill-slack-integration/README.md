# Slack Integration

Slack integration — messaging, channel management, conversation search.

## What it does

A modular skill where each capability maps to one or more Slack Web API methods, and only the requested capability is performed (never unrelated operations combined):

- Send a plain-text message to a channel or DM.
- Send a formatted Block Kit message.
- List channels / conversations.
- Get user info (by name, email, or ID).
- Upload a file.
- Schedule a message (create/delete scheduled Slack messages).
- Search messages in Slack.
- Set the Slack status (e.g. DND).

## How to use

Activated by natural English phrases such as "Send a message to #general in Slack", "Post a message to the engineering channel", "Message someone on Slack by email", "Upload this file to Slack", "List all channels in our Slack workspace", "Find a user on Slack by name", "Schedule a message in Slack for tomorrow at 9am", "Search messages in Slack", or "Set my Slack status to DND". Any reasonable paraphrase of these intents triggers it.

## Configuration

Requires the Slack bot token configured for the agent's Slack integration.

## Requirements

Bundled with Encre Agent; no extra setup.
