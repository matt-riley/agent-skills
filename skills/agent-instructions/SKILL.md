---
name: agent-instructions
description: "Use when creating or updating agent instruction files (AGENTS.md for Pi, copilot-instructions.md for Copilot, per-path guides, or AGENTS.md router) — especially when instruction files are too long, generic, or stale, or when agents repeatedly make the same avoidable mistakes."
license: GNU GPL v3
metadata:
  version: 2.1.0 # x-release-please-version
  category: authoring
  audience: general-coding-agent
  maturity: draft
  kind: task
---

# agent-instructions Skill

## Use this skill when

Create, audit or split agent instructions when a recurring mistake, missing operational gate or stale guide calls for repository-specific guidance.

## Do not use this skill when

- Current instructions, existing skills or automation already solve the problem.
- The deliverable is code, config, lint enforcement, a tutorial or end-user docs. Change the relevant code, tooling or documentation instead.
- For a reusable skill package, use [`skill-creator`](../skill-creator/SKILL.md).

## Inputs to gather

- **Problem:** Get a concrete correction from task history, a session or the user. How often does it recur? Does it block work or cost review cycles?
- **Scope:** Confirm harness and level: user, parent, project, `AGENTS.md` router/roster, path or file type. Check each project in multi-project workspaces.
- **Constraints:** Identify existing tool choices, prior decisions, security, signing and deployment gates to preserve.

## First move

List and read existing instructions, noting last update dates, stale or generic rules, duplicates and gaps. Check harness docs rather than assuming a shared layout:

- **Pi:** `~/.pi/agent/AGENTS.md` or `~/.pi/agent/CLAUDE.md`; project `AGENTS.md` or `CLAUDE.md`.
- **Copilot:** `~/.copilot/copilot-instructions.md`, `.github/copilot-instructions.md`, per-path `.github/instructions/*.md`.

## Workflow

1. Compare recurring mistakes with existing instructions, skills and enforcement. Apply the filter below to **every** existing and proposed line before writing.
2. Mark lines to keep, archive or move to docs. Fix or drop inaccurate rules. Prioritize high-impact guidance and group it at the narrowest applicable scope.
3. Update or create only the necessary files. Follow local section and learned-rule conventions. Give concrete commands, paths or conditions; link supporting decisions instead of restating them.

## Discoverability Filter

Keep a line only if **all three** answers are yes:

1. **Non-discoverable?** Would an agent still lack this information after reading the README, ADRs, code, config, scripts and directory tree?
2. **Accurate?** Do current tools, paths and commands support it? Is the lesson verified rather than speculative?
3. **Materially useful?** Would the line prevent a specific mistake or change an agent's tooling, validation or safety decision? Can the agent act on it immediately?

## Outputs

Scoped instruction files with verified examples and evidence of how the guidance addresses the reported mistake.

## Guardrails

- Exclude stack summaries, directory tours, architecture rationale, generic advice and motivational prose. Use docs, ADRs or code comments for explanations.
- Don't force or forbid tools by preference. Require a concrete repository constraint; explain when and why a particular tool fits. Ask if the reason is missing.
- Don't duplicate linter, type-checker, hook or CI rules. Point agents to the check when its invocation is non-obvious. Keep style, commit formatting and review etiquette in tooling or contributing guidelines.
- Wait for unsettled code and conventions to stabilize before documenting them.

## Validation

- Recheck each line against the filter and read it aloud for clarity. Verify links, paths, commands and examples. Trace learned rules to specific sessions or issues.
- Match existing guide structure. Every in-scope `*.instructions.md` needs both `description` and `applyTo` in YAML frontmatter. Run any instruction linter or validator.
- If possible, replay a small task with an agent. Check whether the mistake recurs; clarify ignored guidance.
- Note the next review date (quarterly for large codebases, twice yearly for small projects) and link related learned rules or decision records.

## Examples

- **Keep an undocumented TypeScript convention:** “Avoid `any` in source files; use `unknown` at module boundaries and narrow with type guards.” Don't repeat what `noImplicitAny` enforces.
- **Drop a directory overview:** `src/`, `tests/` and `docs/` are visible in the tree.
- **Keep a hidden signing gate:** “Sign commits via 1Password SSH signing. Unsigned or GPG-signed commits are rejected. If signing fails, verify 1Password setup and approve authorization in the app.”

## Reference files

- [`references/discoverability-filter.md`](references/discoverability-filter.md) — deeper guidance and worked examples for applying the discoverability filter
- [`references/instruction-examples.md`](references/instruction-examples.md) — real examples of good vs. bad instruction lines across several repositories
