# Notion Integration

Reads, searches, and manages Notion pages and databases via the Notion API v1.

## What it does

A Notion API v1 integration skill. It supports the core operations:

- **Search** pages and databases — `POST /search`.
- **Get page content** — `GET /pages/{id}` + `GET /blocks/{id}/children`.
- **Create page** — `POST /pages`.
- **Update page properties** — `PATCH /pages/{id}`.
- **Create database** — `POST /databases`.
- **Query database** — `POST /databases/{id}/query`.
- **Add comment** — `POST /comments`.
- **Archive/delete page** — `PATCH /pages/{id}` with `archived: true`.

## How to use

Trigger it on phrases like "search Notion", "read this Notion page", "create a page/database", or "query that database". Create an internal integration token, then share the pages/databases with the integration so it has access.

## Configuration

Requires a Notion Integration Token (internal integration). The relevant pages/databases must be shared with the integration, and the token configured for the gateway.

## Requirements

Bundled with Encre Agent; requires a Notion workspace and an internal integration token.
