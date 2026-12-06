# Claude API

Builds LLM-powered applications with the Claude API by choosing the right surface and writing Claude-native code.

## What it does

This skill guides building apps on Claude: choose the surface (Messages API / streaming / tool use) that fits the need, detect the project language, and read the language-specific docs before writing. A key guardrail: when editing an existing file, scan the target for non-Anthropic markers (`import openai`, `from openai`, `langchain_openai`, `OpenAI(`, `gpt-4`, `gpt-5`, `agent-openai.py`, `*-generic.py`, provider-neutral shims). If any is found, stop and tell the user — the code must call Claude through the Anthropic SDK, not a generic provider wrapper.

## How to use

1. Identify the app's needs (chat, agent loop, tool use, streaming).
2. Detect the project language and read the matching Anthropic docs.
3. Before touching a file, scan it for non-Anthropic markers; if present, do not edit it with an Anthropic SDK.
4. Write the integration so every model call goes through the Anthropic SDK.

## Configuration

Requires an Anthropic API key (`ANTHROPIC_API_KEY`) configured for the agent's backend.

## Requirements

Bundled with Encre Agent; uses the active Anthropic-backed model.
