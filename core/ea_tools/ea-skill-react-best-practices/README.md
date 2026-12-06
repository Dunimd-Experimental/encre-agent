# React Best Practices

Applies Vercel's React / Next.js performance rules in the correct order.

## What it does

A performance rulebook for React and Next.js — roughly seven dozen rules across eight categories, presented as an **order, not a menu**: fix the CRITICAL categories first, then the high/medium ones, and use JavaScript micro-optimizations only as a last resort.

- **Fix first:** Waterfalls (CRITICAL) and Bundle Size (CRITICAL) before re-render issues.
- **Categories:** Server-Side (HIGH), Client Fetching (MEDIUM-HIGH), Re-render (MEDIUM), plus rendering, lists, and state.
- **72 rule files** in `rules/` each carry *why*, *incorrect*, *correct*, and *context*; the compiled `AGENTS.md` is read in slices.

## How to use

Trigger it when working on React or Next.js performance. Identify the highest-priority category for the change, then read the relevant rule files and apply them in priority order — do not cherry-pick low-priority JS tricks before fixing the critical issues.

## Configuration

None required.

## Requirements

Bundled with Encre Agent; the rule files and compiled guide ship inside the skill.
