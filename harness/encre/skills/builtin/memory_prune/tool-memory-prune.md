---
name: tool-memory-prune
description: "Retire memory nodes from recall, or bring them back, without deleting the record. Use this to trim noise, stale buffered candidates, or duplicates you already folded with memory_merge; pruning is reversible with action=restore. Do NOT use it to correct a statement (use memory_update) or to contradict one (use memory_link with relation=supersedes). Tips: pass several refs at once, and confirm the ref with memory_search first. Pitfalls: pruning hides the node from recall immediately; human-protected nodes are refused."
hidden: true
context: inline
tier: system-default
author: Dunimd Team
version: 0.5.1
---

# memory_prune

Retire memory nodes from recall, or bring them back, without deleting the record. Use this to trim noise, stale buffered candidates, or duplicates you already folded with memory_merge; pruning is reversible with action=restore. Do NOT use it to correct a statement (use memory_update) or to contradict one (use memory_link with relation=supersedes). Tips: pass several refs at once, and confirm the ref with memory_search first. Pitfalls: pruning hides the node from recall immediately; human-protected nodes are refused.

## Result Semantics

- Returns a per-node report: `- <id>: pruned (restore with action=restore)` / `- <id>: restored` / `- <id>: protected, not pruned` / `- <id>: not found`.
- The first line counts the outcome, e.g. `2/3 node(s) pruned.`
- `Error pruning memory: ...` -- the graph store could not be written; retry after a successful read.
