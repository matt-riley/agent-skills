---
name: code-tour
description: "Use when asked to create a .tour walkthrough — onboarding, PR review, RCA, architecture, or any persona-targeted step-by-step code narrative. Not for codebase exploration without a .tour file output."
license: GNU GPL v3
metadata:
  version: 1.0.2 # x-release-please-version
  category: workflow
  audience: general-coding-agent
  maturity: draft
  kind: task
---

# Code tour

## Use this skill when

The intended output is a shareable VS Code CodeTour `.tour` walkthrough for onboarding, PR review, RCA, architecture or another audience. “Walk me through this” or “vibe check” qualifies only when a persisted artifact is intended.

## Do not use this skill when

Answer chat explanations directly. Route pre-edit maps to `context-map` and repository exploration or documentation to `acquire-codebase-knowledge`. For mixed requests, handle only the `.tour` here.

## Inputs to gather

Confirm an accessible, nonempty repo root. Infer persona, focus, depth (quick, standard, deep), requested files, PR/branch/commit `ref`, `isPrimary` and `nextTour` from the request. Ask only for essential missing context such as a bug description or feature name.

## First move

List the root, read the README and key config, and map directories 1–2 levels deep. Find persona-specific entry points before writing steps. For 100+ files, read the most relevant 2–3 modules deeply instead of skimming everything.

## Workflow

1. Use the [intent map](references/examples.md) to choose step count and types. Check existing `.tours/` for title conflicts and `nextTour` references.
2. Read every referenced file. Verify paths and line numbers; compile each `pattern` regex and confirm it matches a real line. Skip missing requested files and report them rather than substituting silently.
3. Write `.tours/<persona>-<focus>.tour` as [CodeTour JSON](references/codetour-schema.json). Start with a `file` or `directory` anchor (content-only renders blank), then a high-level map, core path and closing content step.
4. Use **SMIG** for every description: Situation, Mechanism, Implication, Gotcha. Explain more than the filename.

## Outputs

Return the validated tour path, a one-paragraph audience and coverage summary, missing-file notices and, for public repositories, a `vscode.dev` share URL.

## Guardrails

- Create only `.tour` JSON. Never create, modify or scaffold other files. Mention `stepMarker` only on request; embedding markers requires source edits outside this skill.
- All `file` and `directory` paths must be repo-root-relative without leading `/` or `./`. Never estimate `line` numbers.
- `commands` runs VS Code commands only, not shell commands.

## Validation

```bash
python skills/code-tour/scripts/validate_tour.py .tours/<name>.tour --repo-root .
```

Check JSON, paths, line bounds, regex matches, URI format, `nextTour`, content-step count and narrative arc. Fix errors and rerun until clean or warnings only.

Without Python, manually confirm the first anchor, relative paths and existence, line bounds and exact `nextTour` title match.

## Examples

- New joiner → setup, directory structure and request lifecycle.
- PR review on `feature/auth-refactor` → changed files and risks.
- Tech lead → module boundaries, design decisions and ingestion-to-storage flow.

## Reference files

- [CodeTour schema](references/codetour-schema.json) — fields, types and structure
- [Annotated tours](references/examples.md) — persona, depth, step count and step types
- [Tour validator](scripts/validate_tour.py) — self-contained, Python 3.8+
