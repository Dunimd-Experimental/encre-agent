# Gmail Cleaner

Bulk-cleans a Gmail inbox via the Gmail API, processing up to 1000 messages per API call.

## What it does

A bulk Gmail cleanup tool. It follows a three-step workflow:

1. **Auth** — uses a saved `gmail_token.pkl` (created on first run or for a new account).
2. **Scan** — counts messages by category (primary, promotions, social, updates, forums) and lists the top 40 senders; run this first to see what you're dealing with.
3. **Clean** — bulk-trash or permanently delete messages, either by sender, by Gmail search query, or from a JSON config file listing `{query, label}` pairs.

## How to use

Run the scan step first to understand the inbox, then issue the cleanup command for the target senders/queries. Use `--token <path>` (e.g. `gmail_token_work.pkl`) when operating on a second account.

## Configuration

None required beyond the Gmail OAuth token file (`gmail_token.pkl`) and a configured Gmail API credential.

## Requirements

Bundled with Encre Agent; requires a Gmail account with the Gmail API enabled and an OAuth token.
