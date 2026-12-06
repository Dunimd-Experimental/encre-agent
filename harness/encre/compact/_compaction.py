#!/usr/bin/env python3
# -*- coding: utf-8 -*-

# Copyright © 2025-2026 Wenze Wei. All Rights Reserved.
#
# This file is part of Encre Agent.
# The Encre Agent project belongs to the Dunimd Team.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# You may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
#
# DISCLAIMER: Users must comply with applicable AI regulations.
# Non-compliance may result in service termination or legal liability.

"""Compaction mechanics helpers for :class:`CompactEngine`.

A pure leaf: it imports no engine symbols, so the dependency arrow stays
one-way (``engine -> _compaction``).  Owns the module-level machinery the
engine orchestrates -- input preparation, summary parsing and section
validation, tool-group sanitisation, the active-archive builder, the
token-budget fallback, and the shared regexes / section reminders they use.
"""

from __future__ import annotations

import re
from typing import Any

from encre.logging_config import get_logger
from encre.utils.msg_shape import is_synthetic_user_message as _is_synthetic_user_message
from encre.utils.tokens import (
    count_message_tokens,
    estimate_tokens,
)
from encre.utils.tokens import (
    estimate_message_tokens as _estimate_message_tokens,  # engine re-export
)

logger = get_logger("encre.compact")

__all__ = [
    "_ANALYSIS_BLOCK_RE",
    "_COMPACT_PROMPT",
    "_PRIMARY_REQUEST_RE",
    "_SUMMARY_BLOCK_RE",
    "_SUMMARY_SECTION_REMINDER",
    "_SectionValidation",
    "_budget_fallback",
    "_build_compacted",
    "_build_post_compact_attachments",
    "_estimate_message_tokens",
    "_fit_messages_to_budget",
    "_generate_summary",
    "_is_synthetic_user_message",
    "_keep_recent_for_window",
    "_prepare_compact_input",
    "_sanitize_tool_groups",
    "_segmented_rescue",
    "_validate_summary_sections",
    "extract_user_requirements",
]


COMPACT_MAX_OUTPUT_TOKENS = 16_384   # max tokens for the summary response
#: Number of most recent image blocks kept as descriptive stubs instead of
#: being collapsed to a bare ``[image]`` marker.
ACTIVE_ARCHIVE_KEEP_IMAGES = 2

# Post-compact attachment re-injection (port of CC's POST_COMPACT budget):
# the summary mentions files but does not carry their contents, so the model
# tends to re-derive stale code from memory right after compaction.  Fresh
# contents of recently touched files are re-read from disk and injected
# under a strict total budget, most-recent first.
POST_COMPACT_ATTACHMENT_TOKEN_BUDGET = 12_000
POST_COMPACT_ATTACHMENT_PER_FILE_TOKENS = 4_000
POST_COMPACT_ATTACHMENT_MAX_FILES = 6
#: Per-file read cap (chars) -- a single giant file must not eat the budget.
_POST_COMPACT_FILE_CHAR_CAP = POST_COMPACT_ATTACHMENT_PER_FILE_TOKENS * 4


_COMPACT_PROMPT = """CRITICAL: Respond with TEXT ONLY. Do NOT call any tools.
- Do NOT use file_read, bash, grep, or ANY other tool.
- You already have all the context you need in the conversation above.
- Tool calls will be REJECTED and will waste your only turn.

Your task is to create a detailed summary of the conversation so far, paying close attention
to the user's explicit requests and your previous actions. The reader of your summary cannot
see the original messages, so the summary must be complete enough to resume the work.

Before writing the final summary, wrap your analysis in <analysis> tags:
1. Walk the conversation chronologically. For each part identify the user's explicit requests
   and intent, your approach, and the key decisions and technical concepts involved.
2. Record the files, functions and code sections touched, quoting the important ones.
3. Record every error and how it was fixed, plus any user feedback that asked for a different
   approach.
4. State precisely where the work stands at the end of the conversation.

Then emit the summary inside <summary>...</summary> with these sections:

1. Primary Request and Intent
2. Key Technical Concepts
3. Files and Code Sections
4. Errors and Fixes
5. Problem Solving
6. All User Messages
7. Pending Tasks
8. Current Work
9. Optional Next Step

Rules:
- Be SPECIFIC: name files, functions, exact error messages, and link the important code.
- "All User Messages" must list every message from the user (not tool results), quoted rather
  than paraphrased. These carry the user's changing intent.
- "Current Work" must describe exactly what was being worked on immediately before this
  summary request, quoting the most recent messages verbatim.
- "Optional Next Step" must follow directly from the most recent explicit request. If the task
  was concluded, say so instead of inventing follow-up work.
- Prioritise recent information over old information and keep the summary under 4000 words.
"""
_ANALYSIS_BLOCK_RE = re.compile(r"<analysis>[\s\S]*?</analysis>", re.IGNORECASE)
_SUMMARY_BLOCK_RE = re.compile(r"<summary>([\s\S]*?)</summary>", re.IGNORECASE)
_PRIMARY_REQUEST_RE = re.compile(
    r"(?:#+\s*)?\d*\.?\s*Primary\s+Request\s+(?:and\s+Intent)?[:\]]*\s*\n(.*?)(?:\n(?:#+\s*)?\d*\.?\s*(?:Key|Files|Errors|Problem|All|Pending|Current|Workspace|Next)|$)",
    re.DOTALL | re.IGNORECASE,
)


def _prepare_compact_input(
    messages: list[dict[str, Any]],
    _system_prompt: str = "",
    token_budget: int = 0,
) -> list[dict[str, Any]]:
    """Strip images/documents from messages, add compact prompt.

    Image handling (P3): the most recent ``ACTIVE_ARCHIVE_KEEP_IMAGES``
    image blocks are kept with a brief description stub instead of the
    generic ``[image]`` marker, so the summary can reference them by
    position.  Older images are still collapsed to ``[image]`` to save
    tokens.  PDF/document content: similarly preserved for the most
    recent entries (text-extracted if available) and stubbed for the
    rest.

    Content is also length-capped so a single huge tool result does not
    blow the summary input budget.  When *token_budget* is positive the
    whole request is fitted into it (head anchor + newest tail), because
    an unbounded history overflows the provider window and the summary
    call itself fails.
    """
    # Pre-scan: identify which image/document blocks are recent enough
    # to keep with descriptive stubs.
    image_count = 0
    document_count = 0
    for msg in messages:
        content = msg.get("content", "")
        if isinstance(content, list):
            for block in content:
                if isinstance(block, dict):
                    if block.get("type") == "image":
                        image_count += 1
                    elif block.get("type") == "document":
                        document_count += 1

    keep_image_threshold = max(0, image_count - ACTIVE_ARCHIVE_KEEP_IMAGES)
    keep_document_threshold = max(0, document_count - 2)
    image_seen = 0
    document_seen = 0

    result: list[dict[str, Any]] = []
    for msg in messages:
        content = msg.get("content", "")

        # Strip image/document blocks from array content
        if isinstance(content, list):
            text_parts = []
            for block in content:
                if isinstance(block, dict):
                    btype = block.get("type", "")
                    if btype == "text":
                        text_parts.append(block.get("text", ""))
                    elif btype == "image":
                        if image_seen >= keep_image_threshold:
                            # Recent image -- keep with a descriptive stub
                            # so the summary knows it exists.  We do not
                            # embed the bytes; we just note position.
                            alt = block.get("alt", "") or block.get("text", "")
                            stub = f"[recent image: {alt[:80]}]" if alt else "[recent image]"
                            text_parts.append(stub)
                        else:
                            text_parts.append("[image]")
                        image_seen += 1
                    elif btype == "document":
                        if document_seen >= keep_document_threshold:
                            # Recent document -- keep a short text stub.
                            text = block.get("text", "") or block.get("alt", "")
                            if isinstance(text, str) and len(text) > 400:
                                text = text[:400] + "..."
                            text_parts.append(
                                f"[recent document excerpt]\n{text}" if text
                                else "[recent document]"
                            )
                        else:
                            text_parts.append("[document]")
                        document_seen += 1
                    else:
                        text_parts.append(str(block)[:200])
            content = " ".join(text_parts)

        if isinstance(content, str) and len(content) > 80_000:
            content = content[:80_000] + "\n... [truncated for compact input]"

        new_msg = dict(msg)
        new_msg["content"] = content
        result.append(new_msg)

    if token_budget > 0:
        result = _fit_messages_to_budget(result, token_budget)

    # Append the compact instruction as a user message
    result.append({
        "role": "user",
        "content": _COMPACT_PROMPT,
    })
    return result


def _fit_messages_to_budget(
    messages: list[dict[str, Any]],
    token_budget: int,
) -> list[dict[str, Any]]:
    """Fit the conversation into *token_budget* for the summary request.

    Keeps the system messages and the first real user message (the task
    anchor -- the summary prompt explicitly asks for the primary request),
    then the newest messages that still fit.  The dropped middle is
    replaced by an explicit omission marker so the summariser knows the
    conversation was cut and does not fabricate continuity.
    """
    total = count_message_tokens(messages)
    if total <= token_budget:
        return messages

    head: list[dict[str, Any]] = []
    idx = 0
    while idx < len(messages) and messages[idx].get("role") == "system":
        head.append(messages[idx])
        idx += 1

    anchor_index = -1
    for i in range(idx, len(messages)):
        msg = messages[i]
        if msg.get("role") == "user" and not _is_synthetic_user_message(msg):
            anchor_index = i
            break

    head_tokens = count_message_tokens(
        head + ([messages[anchor_index]] if anchor_index >= 0 else [])
    )
    remaining = max(0, token_budget - head_tokens)

    tail_indices: list[int] = []
    used = 0
    for i in range(len(messages) - 1, idx - 1, -1):
        if i == anchor_index:
            continue
        tokens = _estimate_message_tokens(messages[i])
        if used + tokens > remaining:
            break
        tail_indices.append(i)
        used += tokens
    tail_indices.reverse()

    kept_indices = set(tail_indices)
    if anchor_index >= 0:
        kept_indices.add(anchor_index)

    # The newest message carries the current state -- it must never be the
    # one that falls off.  If even it exceeds the remaining budget, include a
    # truncated copy so the summary always knows where the work stands.
    newest_index = len(messages) - 1
    add_newest = newest_index >= idx and newest_index not in kept_indices
    if add_newest:
        kept_indices.add(newest_index)

    omitted = 0
    body: list[dict[str, Any]] = []
    for i in range(idx, len(messages)):
        if i not in kept_indices:
            omitted += 1
            continue
        msg = messages[i]
        if add_newest and i == newest_index:
            msg = dict(msg)
            content = msg.get("content", "")
            if isinstance(content, str):
                msg["content"] = content[: max(400, remaining * 2)]
        body.append(msg)

    result: list[dict[str, Any]] = list(head)
    if omitted > 0:
        result.append({
            "role": "user",
            "content": (
                f"[{omitted} earlier messages were omitted so the conversation "
                "fits the summarisation budget. Summarise what you can see and "
                "note the omission in the summary.]"
            ),
            "is_compact_input_marker": True,
        })
    result.extend(body)

    return _sanitize_tool_groups(result)


async def _generate_summary(
    backend: Any,
    messages: list[dict[str, Any]],
    *,
    extra_instruction: str = "",
    enable_caching: bool = False,
) -> str | None:
    """Call the backend to produce a conversation summary.

    Uses a streaming request with:
    - thinking explicitly disabled
    - no tools
    - a compact output token budget
    - optional *extra_instruction* appended to the compact prompt (used
      to re-emphasise required sections when the first attempt was
      lossy)
    """
    text_parts: list[str] = []

    request_messages = messages
    if extra_instruction:
        # Inject the extra instruction as a fresh user message so the
        # model sees it in the same context as the original prompt.
        request_messages = [
            *messages,
            {"role": "user", "content": extra_instruction},
        ]

    # The compact input is a deepcopy of get_context_messages() -- the
    # compaction view spliced with the persisted tail.  That splice can cut
    # through the middle of a tool_call group (orphan tool results or an
    # incomplete assistant group), which OpenAI-compatible backends such as
    # DeepSeek reject with HTTP 400 ("role 'tool' must follow tool_calls").
    # Pair-repair here so every summary/verification call is safe, not just
    # the main-loop requests.
    request_messages = _sanitize_tool_groups(request_messages)

    try:
        async for event in backend.chat(
            messages=request_messages,
            tools=None,        # NO tools during compact
            tool_choice="none",
            temperature=0.0,
            max_tokens=COMPACT_MAX_OUTPUT_TOKENS,
            stream=True,
            enable_caching=enable_caching,
        ):
            from encre.utils.types import BackendText
            if isinstance(event, BackendText) and event.text:
                text_parts.append(event.text)
    except Exception:
        raise

    full_text = "".join(text_parts).strip()
    if not full_text:
        return None

    # Strip <analysis> block
    full_text = _ANALYSIS_BLOCK_RE.sub("", full_text)

    # Extract <summary> block
    m = _SUMMARY_BLOCK_RE.search(full_text)
    if m:
        return m.group(1).strip()

    # If no tags found, return the entire output
    return full_text



def extract_user_requirements(summary: str) -> str:
    m = _PRIMARY_REQUEST_RE.search(summary)
    if m:
        req = m.group(1).strip()
        if len(req) > 800:
            req = req[:800] + "..."
        return (
            "=== User Requirements (extracted from compact summary) ===\n"
            f"{req}\n"
            "=== End User Requirements ==="
        )
    return ""


def _build_compacted(
    messages: list[dict[str, Any]],
    summary: str,
    workspace_context: str = "",
    _system_prompt: str = "",
    session_id: str = "",
) -> list[dict[str, Any]]:
    """Build the compacted message list.

    Structure:
        [system message if present]
        [compact boundary marker + summary, wrapped with continuation rules]
        [post-compact working-file attachments]
        [archive reference hint -- legacy fallback]
        [workspace context if present]
        [first user message -- task anchor]
        [last 4 complete turns, verbatim]

    The first user message is ALWAYS included so the model never forgets
    the original task.  An archive reference is appended so the model
    knows it can request older context if the summary is insufficient.
    Earlier compact blocks are dropped instead of stacked: re-compaction
    must never leave several contradictory summaries in context.
    """
    result: list[dict[str, Any]] = []

    # Keep system message
    for msg in messages:
        if msg.get("role") == "system":
            result.append(dict(msg))
            break

    # Compact boundary marker.  The wrapper tells the model how to resume:
    # without it the model tends to acknowledge the summary or recap the
    # conversation before working, which wastes the post-compact turn.
    summary_content = (
        "This session is being continued from a previous conversation that ran "
        "out of context. The summary below covers the earlier portion of the "
        "conversation.\n\n"
        f"{summary}\n\n"
        "Continue from where you left off without asking the user any further "
        "questions. Resume directly -- do not acknowledge the summary, do not "
        "recap what was happening, and do not preface the answer with "
        '"I\'ll continue" or similar.'
    )
    result.append({
        "role": "user",
        "content": summary_content,
        "name": "compact_summary",
        "is_compact_boundary": True,
        "is_compact_summary": True,
    })

    # Post-compact attachment re-injection: fresh-from-disk contents of the
    # most recently touched files, under a strict token budget (CC's
    # POST_COMPACT budget port).  Prevents the post-compact staleness trap
    # where the model rebuilds code from a summary's memory of a file.
    attachments = _build_post_compact_attachments(messages)
    if attachments:
        result.append({
            "role": "user",
            "content": attachments,
            "is_compact_attachments": True,
        })

    # Archive reference: hint that older context is still available
    if session_id:
        result.append({
            "role": "user",
            "content": (
                "[The full pre-compact conversation history is archived and "
                "available on request. If the summary above missed any critical "
                "details (error messages, file contents, user instructions), "
                "you may request the archive.]"
            ),
            "is_compact_archive_hint": True,
        })

    if workspace_context:
        result.append({
            "role": "user",
            "content": workspace_context,
            "is_compact_context": True,
        })

    # Anchor: first REAL user message (task definition).  Synthetic
    # compaction blocks (previous summaries, archives, hints, workspace
    # context) are skipped so the anchor is the genuine original task even
    # when this session was already compacted before.
    first_user = None
    first_user_idx = -1
    for i, msg in enumerate(messages):
        if msg.get("role") == "user" and not _is_synthetic_user_message(msg):
            first_user = dict(msg)
            first_user_idx = i
            break
    if first_user:
        result.append(first_user)

    # Protected messages: spec definitions and plan messages that must
    # survive compaction so the model never forgets the user's structured
    # requirements.  These are appended right after the first user anchor.
    for msg in messages:
        if msg.get("kind") in ("spec", "goal") or msg.get("is_plan"):
            mid = msg.get("id", "")
            if mid and mid in {m.get("id", "") for m in result}:
                continue
            result.append(dict(msg))

    # Last 4 turns -- increased from 2 to provide more recent context
    # Exclude synthetic (compaction-generated) user messages so that
    # accumulated compression passes don't push keep_from past real turns.
    user_idxs = [
        i for i, m in enumerate(messages)
        if m.get("role") == "user" and not _is_synthetic_user_message(m)
    ]
    if len(user_idxs) >= 4:
        keep_from = user_idxs[-4]
    elif len(user_idxs) >= 2:
        keep_from = user_idxs[-2]
    else:
        keep_from = 0
    keep_from = max(keep_from, first_user_idx if first_user_idx >= 0 else 0)

    seen_ids = {m.get("id", "") for m in result}
    for msg in messages[keep_from:]:
        # Never stack previous compaction artifacts into the new view.
        if (
            msg.get("is_compact_summary")
            or msg.get("is_compact_boundary")
            or msg.get("is_compact_active_archive")
            or msg.get("is_compact_archive_hint")
            or msg.get("is_compact_attachments")
        ):
            continue
        mid = msg.get("id", "")
        if mid and mid in seen_ids:
            continue
        if mid:
            seen_ids.add(mid)
        result.append(dict(msg))

    return _sanitize_tool_groups(result)


def _build_post_compact_attachments(messages: list[dict[str, Any]]) -> str:
    """Build the post-compact attachment re-injection block.

    Walks the pre-compact tool messages in reverse, collects the most
    recently touched file paths (via the same path extractor the execute
    phase uses), re-reads them **fresh from disk** and packs their contents
    into a single block under :data:`POST_COMPACT_ATTACHMENT_TOKEN_BUDGET`.
    Fresh-from-disk matters: a file edited after the last read would
    otherwise resurface stale content.

    Returns an empty string when no file-bearing tool output exists (or
    nothing survived the budget) -- the caller then injects nothing.
    """
    import os

    from encre.utils.loop_helpers import _extract_file_path

    # Most recent unique paths first.
    paths: list[str] = []
    seen: set[str] = set()
    for msg in reversed(messages):
        if len(paths) >= POST_COMPACT_ATTACHMENT_MAX_FILES:
            break
        if msg.get("role") != "tool":
            continue
        content = msg.get("content", "")
        if not isinstance(content, str):
            content = str(content)
        fp = _extract_file_path(msg.get("name", ""), content)
        if not fp or fp in seen:
            continue
        seen.add(fp)
        paths.append(fp)

    used = 0
    kept: list[str] = []
    for fp in paths:
        if used >= POST_COMPACT_ATTACHMENT_TOKEN_BUDGET:
            break
        try:
            if not os.path.isfile(fp):
                continue
            with open(fp, encoding="utf-8", errors="replace") as fh:
                content = fh.read(_POST_COMPACT_FILE_CHAR_CAP)
        except OSError:
            continue
        if not content.strip():
            continue
        note = ""
        if len(content) >= _POST_COMPACT_FILE_CHAR_CAP:
            note = "\n... [truncated at cap]"
        entry = f"### {fp}\n```\n{content}{note}\n```"
        tk = estimate_tokens(entry)
        if tk > POST_COMPACT_ATTACHMENT_PER_FILE_TOKENS:
            # Hard-cap overshoot: trim by characters to the per-file budget.
            keep_chars = max(200, POST_COMPACT_ATTACHMENT_PER_FILE_TOKENS * 4)
            entry = f"### {fp}\n```\n{content[:keep_chars]}\n... [trimmed to per-file cap]\n```"
            tk = estimate_tokens(entry)
        if used + tk > POST_COMPACT_ATTACHMENT_TOKEN_BUDGET:
            continue
        kept.append(entry)
        used += tk

    if not kept:
        return ""
    return (
        "## Working Files (re-injected from disk after compaction)\n"
        "Fresh contents of the files touched most recently before the "
        "compaction.  They are authoritative -- do NOT rely on remembered "
        "versions from before the summary.\n\n"
        + "\n\n".join(kept)
    )


def _sanitize_tool_groups(
    messages: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """Remove / repair tool_call groups so the backend never rejects a turn.

    Handles two orphan shapes that both produce 400 errors -- the classic
    pause/resume failure where a cancelled turn leaves a half-finished
    assistant+tools block behind:

    1. **Orphan tool result** -- a ``role:tool`` message whose
       ``tool_call_id`` no preceding kept assistant declared. The backend
       rejects this as "tool_use_id not found". Fixed by dropping it.

    2. **Incomplete assistant group** -- an assistant ``tool_calls`` block
       missing one or more matching tool_results (a tool was cancelled mid
       turn before its result was written). The backend rejects this as
       "messages must end with a tool_result" / "insufficient tool messages".
       Fixed by synthesizing an error tombstone for each missing id, so the
       already-executed sibling results are preserved instead of dropping the
       whole group.

    An assistant block whose ``tool_calls`` carry no usable id at all is
    dropped together with its trailing tool messages, since it can never be
    matched.
    """
    if not messages:
        return messages

    # tombstone body reused for every synthesized missing result
    tombstone = (
        "[Error: This tool call's result was not persisted. "
        "The tool did not complete.]"
    )

    result: list[dict[str, Any]] = []
    # ids declared by the IMMEDIATELY preceding kept assistant group.  A
    # tool result is only valid while it stays inside the consecutive tool
    # run that directly follows that assistant.  DeepSeek/OpenAI validate
    # ADJACENCY ("Messages with role 'tool' must be a response to a
    # preceding message with 'tool_calls'"), so a result whose id was
    # declared earlier but separated from its host assistant by a
    # user/system message (duplicate result, late-arriving result after
    # pause/resume, interleaved steer injection) must be dropped, not kept.
    pending_declared: set[str] = set()
    # DeepSeek additionally validates GLOBAL uniqueness of every
    # tool_call_id across the whole request ("Duplicate value for
    # 'tool_call_id' ... HTTP 400"), so an id may be declared / answered at
    # most once no matter which group it belongs to.
    global_seen: set[str] = set()
    i = 0
    n = len(messages)
    while i < n:
        msg = messages[i]
        role = msg.get("role", "")

        if role == "tool":
            tid = msg.get("tool_call_id", "")
            # Keep only while still inside the tool run of the preceding
            # kept assistant and only if that assistant declared this id.
            if tid and tid in pending_declared:
                result.append(dict(msg))
            # else: orphan / duplicate / late result -> drop
            i += 1
            continue

        if role == "assistant" and msg.get("tool_calls"):
            tool_calls = msg["tool_calls"]
            # An aborted stream can commit the same tool_call twice inside
            # ONE assistant message.  Keep the first occurrence per id and
            # never re-declare an id an earlier kept group already used:
            # the API rejects duplicated ids within tool_calls just like
            # duplicated tool results.
            deduped_calls: list[dict[str, Any]] = []
            for tc in tool_calls:
                if not isinstance(tc, dict):
                    deduped_calls.append(tc)
                    continue
                cid = tc.get("id", "")
                if cid and (cid in global_seen or
                            any(c.get("id") == cid for c in deduped_calls)):
                    continue
                deduped_calls.append(tc)
            expected = {
                tc.get("id", "") for tc in deduped_calls if tc.get("id")
            }
            if not expected:
                # Assistant claims tool_calls but none have an id -- the
                # block can never be matched.  Drop it and any immediately
                # following tool messages so the API never sees an
                # unmatched tool_call block.
                i += 1
                while i < n and messages[i].get("role") == "tool":
                    i += 1
                continue

            # Collect following tool results (consecutive tool messages).
            j = i + 1
            found: set[str] = set()
            while j < n and messages[j].get("role") == "tool":
                tid = messages[j].get("tool_call_id", "")
                if tid:
                    found.add(tid)
                j += 1

            missing = expected - found
            # Keep the assistant + the FIRST result per declared id.  A
            # double-appended result (aborted turn retried) must not
            # survive twice -- the API rejects the duplicate id.  Any
            # other tool messages in the consecutive run are orphans
            # (their id belongs to no preceding kept assistant) -- drop.
            declared_results: list[dict[str, Any]] = []
            got: set[str] = set()
            for k in range(i + 1, j):
                tid = messages[k].get("tool_call_id")
                if tid in expected and tid not in got:
                    got.add(tid)
                    declared_results.append(dict(messages[k]))
            assistant_msg = dict(msg)
            assistant_msg["tool_calls"] = deduped_calls
            result.append(assistant_msg)
            pending_declared = set(expected)
            result.extend(declared_results)
            if missing:
                # Incomplete group -- synthesize tombstones for the missing
                # ids so the sibling results are preserved instead of
                # discarding the whole turn's work.
                for mid in missing:
                    result.append({
                        "role": "tool",
                        "tool_call_id": mid,
                        "content": tombstone,
                    })
            global_seen |= expected
            i = j
            continue

        # Any non-tool message (user / system / plain assistant) closes the
        # current tool run: results appearing after it can no longer be
        # paired adjacently with the earlier assistant.
        result.append(dict(msg))
        pending_declared = set()
        i += 1

    return result


def _keep_recent_for_window(context_window: int) -> int:
    """Scale the kept-recent-turns count by the model context window.

    Small-window models must retain fewer turns or the last-resort
    truncation itself still overflows the window.
    """
    if context_window <= 0:
        return 4
    if context_window >= 128_000:
        return 8
    if context_window >= 32_000:
        return 6
    if context_window >= 16_000:
        return 4
    return 2


def _budget_fallback(
    messages: list[dict[str, Any]],
    _context_window: int,
    keep_recent: int = 4,
) -> list[dict[str, Any]] | None:
    """Last-resort budget-based truncation when the model call fails.

    Keeps: system + first user + spec anchors + last *keep_recent* turns.

    The effective turn count is clamped by the model's context window
    (see :func:`_keep_recent_for_window`) so small-window models do not
    overflow even with the extended fallback.
    """
    # Scale down for small windows; explicit call sites may ask for more
    # turns on large-window models, but the window always wins.
    keep_recent = min(keep_recent, _keep_recent_for_window(_context_window))
    if len(messages) <= keep_recent * 2 + 2:
        return list(messages)

    system = [m for m in messages if m.get("role") == "system"]
    first_user = None
    for m in messages:
        if m.get("role") == "user" and not _is_synthetic_user_message(m):
            first_user = dict(m)
            break

    # Protected messages: specs and plans that must survive truncation.
    protected = []
    for m in messages:
        if m.get("kind") in ("spec", "goal") or m.get("is_plan"):
            mid = m.get("id", "")
            if mid and mid == (first_user or {}).get("id", ""):
                continue
            protected.append(dict(m))

    non_system = [m for m in messages if m.get("role") != "system"]
    recent = non_system[-(keep_recent * 2):]

    result = system + ([first_user] if first_user else []) + protected + recent
    return _sanitize_tool_groups(result)


# ── P1 segmented rescue ─────────────────────────────────────


async def _segmented_rescue(
    messages: list[dict[str, Any]],
    backend: Any,
    _failure_count: int = 0,
    max_segments: int = 3,
) -> list[dict[str, Any]] | None:
    """P1 circuit-breaker rescue: summarise in segments.

    When the full conversation cannot be summarised in one pass
    (context overflow, API error, etc.), we slice the messages into
    ``max_segments`` roughly-equal chunks and summarise each
    independently.  Each segment is small enough to succeed, and the
    concatenation gives us a richer summary than a single budget
    truncation.

    Returns a compacted message list, or ``None`` if every segment
    fails (caller should fall back to ``_budget_fallback``).
    """
    if len(messages) < 6:
        return None

    # Slice into segments at user-message boundaries so each segment
    # is a coherent chunk of the conversation.
    user_indices = [i for i, m in enumerate(messages) if m.get("role") == "user"]
    if len(user_indices) < 2:
        return None
    chunk_size = max(1, len(user_indices) // max_segments)
    boundaries = [user_indices[i] for i in range(0, len(user_indices), chunk_size)]
    if boundaries[-1] != len(messages):
        boundaries.append(len(messages))

    segment_summaries: list[str] = []
    try:
        _window = backend.context_window_size()
    except Exception:
        _window = 0
    _segment_budget = (
        max(2_000, _window - COMPACT_MAX_OUTPUT_TOKENS - 4_000)
        if _window > 0 else 0
    )
    for seg_idx in range(len(boundaries) - 1):
        start = boundaries[seg_idx]
        end = boundaries[seg_idx + 1]
        segment = messages[start:end]
        if len(segment) < 2:
            continue
        try:
            seg_input = _prepare_compact_input(
                segment, "", token_budget=_segment_budget,
            )
            seg_summary = await _generate_summary(backend, seg_input)
            if seg_summary and len(seg_summary) >= 50:
                segment_summaries.append(
                    f"### Segment {seg_idx + 1}\n{seg_summary.strip()}"
                )
        except Exception as exc:
            logger.warning(
                "[segmented_rescue] segment %d failed: %s", seg_idx + 1, exc,
            )
            continue

    if not segment_summaries:
        return None

    # Build the result: system + combined summary + first user + last turns
    combined_summary = (
        "## Segmented Rescue Summary\n"
        "The full conversation was too large for a single summary, so it "
        "was split and summarised in segments.\n\n"
        + "\n\n".join(segment_summaries)
    )
    return _build_compacted(messages, combined_summary, "", "", "")


# ── P2 summary validation ────────────────────────────────────


_REQUIRED_SECTION_HEADINGS: tuple[str, ...] = (
    "Primary Request and Intent",
    "Key Technical Concepts",
    "Files and Code Sections",
    "Errors and Fixes",
    "Problem Solving",
    "All User Messages",
    "Pending Tasks",
    "Current Work",
    "Optional Next Step",
)

#: Sections without which the summary cannot resume the work.  Missing any
#: of these means the summary silently lost the task -- only then is it
#: worth a rescue.  Cosmetic headings must never throw a summary away.
_CRITICAL_SECTION_HEADINGS: tuple[str, ...] = (
    "Primary Request and Intent",
    "All User Messages",
    "Current Work",
)


class _SectionValidation:
    """Result of :func:`_validate_summary_sections`."""

    __slots__ = ("critical_ok", "found", "missing", "ok")

    def __init__(self, found: list[str], missing: list[str]) -> None:
        self.found = found
        self.missing = missing
        self.ok = not missing
        lowered_missing = {m.lower() for m in missing}
        self.critical_ok = not any(
            c.lower() in lowered_missing for c in _CRITICAL_SECTION_HEADINGS
        )


def _validate_summary_sections(summary: str) -> _SectionValidation:
    """P2: confirm the model-generated summary covers the required sections.

    The compact prompt REQUIRES these headings; a missing heading usually
    means the model ran out of output tokens or hallucinated structure.
    Heading detection is intentionally cheap (case-insensitive substring)
    and is only used to decide whether one reminder retry is worthwhile --
    it never triggers an LLM verification call.
    """
    if not summary:
        return _SectionValidation(found=[], missing=list(_REQUIRED_SECTION_HEADINGS))

    found: list[str] = []
    missing: list[str] = []
    lowered = summary.lower()
    for heading in _REQUIRED_SECTION_HEADINGS:
        # Match either the literal heading or its lowercased prefix
        # (e.g. "1. Primary Request" or "### Primary Request and Intent")
        needle = heading.lower()
        if needle in lowered or needle[:25] in lowered:
            found.append(heading)
        else:
            missing.append(heading)
    return _SectionValidation(found=found, missing=missing)


_SUMMARY_SECTION_REMINDER = (
    "Your previous summary was missing some required sections.  "
    "Please RE-EMIT the full summary with ALL 9 sections present and clearly headed:\n"
    "1. Primary Request and Intent\n"
    "2. Key Technical Concepts\n"
    "3. Files and Code Sections\n"
    "4. Errors and Fixes\n"
    "5. Problem Solving\n"
    "6. All User Messages\n"
    "7. Pending Tasks\n"
    "8. Current Work\n"
    "9. Optional Next Step\n"
    "Wrap the response in <summary>...</summary> tags.  Do NOT skip any section."
)

