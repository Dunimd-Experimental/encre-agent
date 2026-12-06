# Skill authoring reference

A **skill package** (`ea-skill-*`) ships one or more `SKILL.md` files. The
harness scans `<module>/skills/<name>/SKILL.md` after installing the package;
there is no `get_skills()` method and no registration call.

## Manifest

```python
manifest = PluginManifest(
    name="ea-skill-my-skill",
    display_name="My Skill",
    version="0.1.0",
    description="...",
    author="you",
    license="Apache-2.0",
    source=PluginSource.INSTALLED,
    tier="user",
    permissions=[],
    provides_skills=["my-skill"],
)
```

`permissions=[]` is correct: skills need no runtime surface.

## SKILL.md

```yaml
---
name: my-skill
description: One sentence describing the task and when to trigger it.
aliases: [my skill, 我的技能]
when_to_use: The user asks for ...
argument_hint: what to act on
user_invocable: true
context: inline
resources: references/*, templates/*
---
```

Body: goal, numbered procedure, rules, output format. Keep it under ~16 KB;
only the first 16 KB is injected when the skill activates.

### Frontmatter fields

| Field | Meaning |
|---|---|
| `name` | Skill id (must equal `provides_skills`). |
| `description` | Used by `manage(action="discover")`; include trigger words. |
| `aliases` | Extra discovery terms (Unicode is supported). |
| `when_to_use` | Natural-language routing hint. |
| `argument_hint` | Placeholder shown for `/skill-name <arg>`. |
| `user_invocable` | Allow `/skill-name`; default true. |
| `context` | `inline` (same turn) or `fork` (sub-session). |
| `resources` | Globs relative to the skill dir, appended on activation (128 KB cap). |
| `hidden` | Hide from discovery. |
| `auto_activate` | Activate without being asked (rare). |
| `allowed-tools` | Restrict tools for a forked skill. |

Put long material in `references/*.md` and list it in `resources`; put templates
in `templates/*` and instruct the model to write them verbatim.

## Flat tool guide

`<module>/skills/tool-<name>.md` uses the same frontmatter with
`name: tool-<name>`. It is auto-loaded the first time the tool is used, so it
should contain usage examples and failure modes rather than marketing prose.
