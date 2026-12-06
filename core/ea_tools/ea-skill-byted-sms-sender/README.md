# Byted SMS Sender

Volcengine SMS service management tool (API version 2026-01-01) — sending SMS and querying message groups, templates, send details, status, and statistics.

## What it does

Six API operations over the Volcengine SMS service:

- **send\sms** — send an SMS.
- **list\sub\account** — query message groups.
- **list\signature** — query signatures.
- **list\sms\template** — query templates.
- **list\sms\send\log** — query send logs.
- **list\total\send\count\stat** — query overall send statistics.

Before use, the skill checks that the required credentials are configured.

## How to use

Trigger it when the user needs cloud communication features — sending SMS, or querying message groups, template information, sending details, status, or overall sending statistics. Call the matching operation from the six above.

## Configuration

Requires the Volcengine SMS credentials (access key / secret) documented in the skill; verified by the pre-use check.

## Requirements

Bundled with Encre Agent; requires Volcengine SMS credentials.
