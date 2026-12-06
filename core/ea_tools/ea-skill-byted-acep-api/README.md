# Byted ACEP API

Operates Volcano Engine cloud phone instances through a local CLI helper.

## What it does

A skill for the Volcano Engine ACEP (cloud phone) API, using the package's built-in `scripts/vephone_cli.py` (plus `scripts/core/`). It can be run directly from the skill package directory without the repo root. Capabilities:

- **Query** instances and resources, host and data-center capacity.
- **Screenshots** — capture a cloud phone screen.
- **Exec** — run commands on an instance.
- **Tasks** — query task state.
- **Applications** — list/manage installed apps.
- **Metadata** — tags, DNS, and routing.

It is intended for operating *authorized test* cloud phone instances only.

## How to use

Trigger it when the user needs to control or inspect a Volcano Engine ACEP cloud phone. Run the helper with the appropriate subcommand and arguments for the operation.

## Configuration

Requires the Volcano Engine ACEP API credentials (access key / secret) for the target project.

## Requirements

Bundled with Encre Agent; requires Python 3 for the bundled CLI helper and valid ACEP credentials.
