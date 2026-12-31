---
name: context-map
description: Use when the user explicitly wants a pre-edit scoping pass — mapping candidate files, tests, and reference patterns before implementation. Not for general multi-file tasks unless the user asks "what files are involved" or requests a context map.
license: GNU GPL v3
metadata:
  version: 2.0.1 # x-release-please-version
  category: workflow
  audience: general-coding-agent
  maturity: draft
  kind: task
---

# Context map

## Use this skill when

The user explicitly asks for a pre-edit map of affected files, tests and reference patterns, especially across packages or layers. A multi-file task alone isn't a trigger.

## Do not use this skill when

- The brief is unclear: use `reverse-prompt` first. For a narrow, known edit, proceed directly.
- The user wants a phased plan, dependencies, rollout or handoff: use [`implementation-review`](../implementation-review/SKILL.md) or [`workflow-contracts`](../workflow-contracts/SKILL.md).

## Inputs to gather

Task, file/symbol/package hints, any anchoring command or failing test, and intended next phase (`answer`, `plan` or `implement`).

## First move

Locate the likely entry point from the request or failing test.

## Workflow

1. Follow the [search playbook](references/search-playbook.md) through direct dependencies, callers and adjacent files.
2. Locate nearby tests and at least one analogous implementation before suggesting edits.
3. Note build, config, generated-file or cross-package ownership risks only where the trace encounters them.

## Outputs

Use the [map format](references/output-shape.md): group entry points, dependencies, tests, patterns and risks by role. Separate confirmed files from likely follow-ups. End with the next files to read, planning handoff or scoped implementation step.

## Guardrails

Finish the map before editing. Stop when the next step is clear; don't inventory the repo or invent dependencies. Name any unread files that could change the scope.

## Validation

Verify paths, tests, reference patterns and inter-skill Markdown links exist. Check the proposed next step follows from the evidence.

## Examples

- `Map the files and tests for a new Lore memory tool before editing.`
- `Which packages use the shared validator, and which tests should I read first?`

## Reference files

- [`references/output-shape.md`](references/output-shape.md) - the required sections and example structure for a context-map response
- [`references/search-playbook.md`](references/search-playbook.md) - discovery order for candidate files, dependencies, tests, patterns, and risks
- [`assets/examples.md`](assets/examples.md) - concrete request examples showing when the skill should trigger
