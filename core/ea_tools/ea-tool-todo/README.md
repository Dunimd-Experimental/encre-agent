# Todo

Maintains the session's structured task list, rendered live on the frontend plan card.

## What it does

A `todo` tool with `pending` / `in_progress` / `completed` actions. The list is the single source of truth for multi-step work: it is rendered on the frontend as a plan card (via the PlanUpdate channel), persisted on the session so it survives across turns, and returned in full on every call so the model never has to reconstruct it from context. Semantics are replace-the-whole-list — each call submits the complete up-to-date list — with stable per-item ids preserved across calls.

## How to use

Use it for complex multi-step work (3+ steps) or when the user asks to track tasks; update status the moment work happens, one step at a time. Keep exactly one `in_progress` item (parallel work may have a few); mark items completed immediately, never in batches; submit the FULL updated list every time, reusing unchanged items as-is. Skip it for single trivial actions, pure Q&A, or tasks finished in one tool call. Omitting items deletes them (replacement semantics); the list is capped at 50.

## Configuration

None required.

## Requirements

Bundled with Encre Agent; no extra setup.
