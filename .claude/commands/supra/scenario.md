---
description: >
  Pre-implementation edge-case explorer for supra features.
  Decomposes a proposed change across 12 supra-specific dimensions
  (WAF/reCAPTCHA, selector drift, auth lifecycle, batch resume, data layer,
  cross-platform paths, error propagation, observability) and produces a
  severity-ranked scenario table and BDD skeleton.
---

# `/supra:scenario [feature description]`

**Read `skills/scenario/SKILL.md` and follow its protocol now**, passing `$ARGUMENTS` as the feature or change description.

> Do **not** call `Skill(skill="scenario")` — the repo's `skills/*/SKILL.md` files are plain Markdown, not registered as Skill-tool-invocable (only `.claude/commands/supra/*` are). Invoking it errors with `Unknown skill: scenario`. Read the file directly instead.

The skill at `skills/scenario/SKILL.md` covers 12 dimensions tuned to supra's
known failure surfaces and outputs:
- A severity-ranked scenario table (Critical / High / Medium / Low)
- Must-cover acceptance criteria for the PLAN.md task
- Suggested BDD `Scenario:` blocks for `tests/features/`
- Cross-references to open KNOWN_ISSUES entries

**Typical order:** `/supra:predict` → `/supra:scenario` → PLAN.md task → `/supra:check` → PR.
