---
name: skill-creator
description: "Build, upgrade, or standardise a specific skill package in the current catalog. Use when adding a skill directory, reconciling its authoring contract, improving metadata/examples/evals, or tightening trigger boundaries — not for one-off prompt advice."
license: GNU GPL v3
metadata:
  version: 2.0.1 # x-release-please-version
  owner: mattriley
  category: authoring
  audience: general-coding-agent
  maturity: stable
  kind: task
---

# Skill Creator

## Use this skill when

Create or upgrade a reusable catalog skill, including triggers, references, metadata and evals.

## Do not use this skill when

Use instructions for always-on guidance, agents for roles, extensions for deterministic runtime behavior and MCP for external integrations. Answer one-off prompts directly.

## Inputs to gather

For a specific skill, gather the user problem, 2–3 representative prompts, nearest alternatives, failure cases and existing checks.

## First move

For a generic starter request, return `assets/new-skill-starter/` without further discovery. Explain the split between workflow, references and evals, include target validation commands and note scripts are opt-in.

## Workflow

1. Check `skills/README.md` and neighboring skills. Reuse an existing skill if it already owns the deliverable.
2. Write the description and positive and negative body triggers first. Test near misses against the closest alternative.
3. Keep the first action, decision points, guardrails and proof of success in `SKILL.md`. Move longer examples and rare cases to purpose-named references with explicit load conditions.
4. Add evals for representative tasks and routing boundaries. Add scripts only for repeated fragile procedures and assets only for reusable deliverables.

## Guardrails

Follow `references/catalog-standard.md` over imported conventions. Keep paths portable and license under GNU GPL v3 (repository-root `LICENSE`). Omit empty sections, redundant checklists and harness-specific packaging.

## Validation

- Primary check: `python _shared/validate-skills.py skills` (or `npm run validate`) after any edit. This is the official catalog gate (frontmatter,  canonical headings including the fuller taught set, release metadata, support links, stable evals requirement, inter-skill links).
- For detailed local authoring lint (extra heading requirements, concrete Examples/Reference files content, no orphaned support files, kind-specific rules): `node skills/skill-creator/scripts/validate-skill-library.mjs skills/<name>/SKILL.md` (or run over the whole catalog).
- When delivering or documenting a new skill scaffold, confirm it passes the primary validator and has the expected support files + (when appropriate) evals.
- Re-read `skills/README.md` alongside the changed skill to confirm the boundary does not overlap ambiguously with nearby skills.

## Examples

- `Update an existing skill so it has better metadata, examples, and trigger coverage.`
- `Tighten this skill's description, anti-triggers, and eval prompts so it routes more reliably.`
- `Help me decide whether this reusable workflow belongs in a skill, instructions, an agent, or an extension.`

## Reference files

- Read `references/examples.md` when drafting trigger language or checking whether a revised description still matches representative create-or-upgrade requests.
- Read `references/edge-cases.md` when the request is ambiguous, overlaps another customization surface, or risks adding scripts or assets without clear justification.
- Read `references/new-skill-package.md` when the task is to hand back a copy-ready starter bundle with frontmatter, support files, evals, and validation commands for the new skill.
- Read `references/catalog-standard.md` when you need the governing authoring principles, frontmatter spec, or directory structure guidance.
- Read `references/frontmatter-contract.md` when you need detailed frontmatter fields, validator rules, troubleshooting, or metadata examples.
- Read `references/authoring-checklist.md` when doing a final structure, activation, layering, and quality check.
- Read `references/layering-guide.md` when deciding whether guidance belongs in instructions, a skill, a specialized agent, or an extension.
- Read `references/import-rewrite-contract.md` when adapting an upstream skill into this catalog.
- Read `references/quality-and-anti-patterns.md` when pressure-testing package shape, descriptions, or support-file boundaries.
- Read `assets/skill-template.md` when you need the canonical `SKILL.md` outline, section headings, or eval file schemas.
- Copy `assets/new-skill-starter/` into the new skill directory when creating a skill from scratch; replace all placeholders before treating it as ready.
- Run [`scripts/validate-skill-library.mjs`](scripts/validate-skill-library.mjs) for the stricter local authoring and support-file checks when the target package needs them.
