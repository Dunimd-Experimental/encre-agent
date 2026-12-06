# Douyin Interactive Content Publish

One-click publish tool for Interactive Space — uploads a zip + icon to create or update interactive space apps.

## What it does

Completes the full workflow from a local zip package to publishing and going live for Interactive Space works. The core principle is to **minimize user input** by automatically inferring information through zip-package analysis, requiring only user confirmation.

- **Interaction principles** guide how the package is analyzed and what is inferred.
- **MCP server information** provides the upload API (detailed specs in `references/api.md`).
- **Execution flow** drives zip analysis → confirmation → upload → go live.
- **Output format** reports the publish result clearly.

## How to use

Invoke this skill to publish an Interactive Space work. When asking the user a question or requesting input, always clearly specify where and how to input — users may be in different IDE environments (Trae, Cursor, etc.) with different input methods.

## Configuration

None required.

## Requirements

Bundled with Encre Agent; requires the Interactive Space MCP upload endpoint (see `references/api.md`).
