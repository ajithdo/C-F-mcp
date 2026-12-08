# `.claude/` — repo-local Claude Code surface

This directory holds **internal maintainer workflows** that are bundled with the repo so any contributor running Claude Code in this checkout gets the same environment.

> Distinct from `skills/supra/SKILL.md` at the repo root, which is the **published** Skill end users install into their own Claude Code to learn how to use `supra` from agent contexts. `.claude/` is for *us*, the maintainers; `skills/` is for *them*, the users.

## Layout

```
.claude/
├── README.md              ← this file
└── commands/              ← repo-local slash commands
    └── supra/             ← `/supra:*` namespace (avoids collision with built-ins)
        ├── check.md       ← `/supra:check` — hygiene + ruff + pyright + pytest
        ├── status.md      ← `/supra:status` — full plan state (file, goal, progress, next task)
        ├── next.md        ← `/supra:next` — next unchecked task only
        ├── active.md      ← `/supra:active` — which plan is active, goal only
        ├── plan.md        ← `/supra:plan <feature>` — create a task-by-task implementation plan
        ├── known-issues.md← `/supra:known-issues` — open/mitigated items
        ├── changelog.md   ← `/supra:changelog` — [Unreleased] + last tagged
        └── release.md     ← `/supra:release` — full release flow (signed tags)
```

Optional additions when needed:

```
.claude/
├── settings.json          ← Claude Code settings (NOT committed if user-specific)
├── hooks/                 ← repo-local PreToolUse / PostToolUse / Stop hooks
└── skills/                ← internal maintainer skills (not for end users)
    └── <name>/SKILL.md
```

## Adding a slash command

Drop a Markdown file into `commands/supra/` to add a `/supra:<name>` command. Filename (without `.md`) becomes the command name. The first paragraph is the description Claude shows in `/help`. The rest is the prompt the agent executes. **Use the `supra/` subdirectory** so commands stay namespaced and don't collide with Claude Code built-ins or user-global commands.

Example: `commands/supra/foo.md` → invoked as `/supra:foo`.

## Adding an internal skill

Same shape as the published one in `skills/supra/`:

```markdown
---
name: my-skill
description: When to invoke this skill (1-2 sentences).
---

# Body of the skill — how to do the thing.
```

Drop into `.claude/skills/<name>/SKILL.md`.

## Settings

`settings.json` is intentionally not committed by default — permissions and tool allowlists are usually a per-developer preference. If we ever agree on a project-wide set (e.g. always allow `uv run pytest` without a prompt), commit it then.

## Hooks

Same caveat as settings — repo-local hooks override user hooks and can surprise contributors. Only commit a hook when there's a strong, project-wide reason (e.g. block commits that would expose secrets).

## See also

- [CLAUDE.md](../CLAUDE.md) — project memory hub for any AI agent.
- [docs/INDEX.md](../docs/INDEX.md) — full documentation index.
