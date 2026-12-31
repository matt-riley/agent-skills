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
3. Keep the first action, decision points, guardrails and proof of success in `SKILL.md`. Move lookup detail and rare cases to purpose-named references with explicit load conditions.
4. Add evals for representative tasks and routing boundaries. Add scripts only for repeated fragile procedures and assets only for reusable deliverables.

## Guardrails

Follow `references/catalog-standard.md` over imported conventions. Keep paths portable and license under GNU GPL v3 (repository-root `LICENSE`). Omit empty sections, redundant checklists and harness-specific packaging.

## Validation

Run the catalog-wide gate after any edit, then the stricter check and evals for the target skill's own path. `references/catalog-standard.md` lists the commands. Re-read `skills/README.md` beside the changed skill to confirm that the boundary is clear, then refine it from real tasks.

## Examples

- `Update an existing skill so it has better metadata, examples, and trigger coverage.`
- `Tighten this skill's description, anti-triggers, and eval prompts so it routes more reliably.`
- `Help me decide whether this reusable workflow belongs in a skill, instructions, an agent, or an extension.`

## Reference files

- Read `references/catalog-standard.md` for package layout, authoring rules, new-skill registration, and validation commands.
- Read `references/frontmatter-contract.md` when choosing frontmatter or `agents/openai.yaml` values.
- Read `references/layering-guide.md` when deciding between instructions, a skill, an agent, an extension, and MCP.
- Read `references/import-rewrite-contract.md` when adapting an upstream skill.
- Read `assets/skill-template.md` for the purpose of each section and eval file.
- Copy `assets/new-skill-starter/` when creating a skill, and replace every placeholder.
- Run `scripts/validate-skill-library.mjs` for the stricter authoring checks.
