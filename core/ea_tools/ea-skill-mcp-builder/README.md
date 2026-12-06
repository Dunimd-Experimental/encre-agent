# MCP Builder

Builds high-quality MCP (Model Context Protocol) servers that connect LLMs with external APIs and services, with a comprehensive workflow from research to evaluation.

## What it does

The skill creates MCP servers that let LLMs interact with external services through well-designed tools. The process is four phases:

1. **Deep Research & Planning** — understand the API, design the tool surface.
2. **Implementation** — build the server and tools.
3. **Review & Test** — verify behavior and edge cases.
4. **Create Evaluations** — generate 10 evaluation questions (XML format) that test whether LLMs can effectively use the MCP server.

Reference files are loaded during development, and key URLs are provided for the MCP spec and SDKs.

## How to use

Trigger it when building an MCP server — connecting an LLM to a new API/service. Follow the four phases, loading the reference files during development and finishing with the evaluation suite.

## Configuration

Requires the target API's credentials and the MCP SDK for the chosen language.

## Requirements

Bundled with Encre Agent; the target service's API and the MCP SDK.
