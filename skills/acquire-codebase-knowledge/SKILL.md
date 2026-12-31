---
name: acquire-codebase-knowledge
description: "Use this skill when the user explicitly asks to map, document, or onboard into an existing codebase. Trigger for prompts like \"map this codebase\", \"document this architecture\", \"onboard me to this repo\", or \"create codebase docs\". Do not trigger for routine feature implementation, bug fixes, or narrow code edits unless the user asks for repository-level discovery."
license: GNU GPL v3
metadata:
  version: 1.0.2 # x-release-please-version
  category: workflow
  audience: general-coding-agent
  maturity: draft
  kind: task
---
# Acquire Codebase Knowledge

## Use this skill when

The user explicitly requests repository-level mapping, architecture documentation, or onboarding.

## Do not use this skill when

Read a single file directly. Skip routine fixes and features; use `context-map` for narrow pre-edit discovery and `writing-and-editing` for a user-facing README.

## Inputs to gather

Note any focus areas. Default to all seven documents.

## First move

From the project root, run [scan.py](scripts/scan.py) (Python 3.8+) using the appropriate repo-relative path, never a machine-local absolute path:

```bash
python3 skills/acquire-codebase-knowledge/scripts/scan.py --output docs/codebase/.codebase-scan.txt
# Alternative for repositories using .github/skills/:
python3 .github/skills/acquire-codebase-knowledge/scripts/scan.py --output docs/codebase/.codebase-scan.txt
```

## Workflow

Copy and track these phases in order:

- [ ] **Scan and read intent.** After scanning, find and read README, ARCHITECTURE, PRD, TRD, ROADMAP, SPEC, DESIGN and top-level docs. Summarize stated intent **before opening source**.
- [ ] **Investigate.** Use the [inquiry checkpoints](references/inquiry-checkpoints.md) and scan results (code metrics, CI/CD, containers, security, performance and testing) to guide source checks. For multiple manifests, unfamiliar files or no `package.json`, consult [stack detection](references/stack-detection.md).
- [ ] **Populate.** Copy the seven linked templates into `docs/codebase/`. Complete core sections; add optional sections only where complexity warrants.
- [ ] **Validate, repair and verify** all seven documents, even in focus mode.

## Outputs

Produce exactly these documents in order, unless a focus area takes priority:

1. [STACK.md](assets/templates/STACK.md) — language, runtime, frameworks, all dependencies
2. [STRUCTURE.md](assets/templates/STRUCTURE.md) — directory layout, entry points, key files
3. [ARCHITECTURE.md](assets/templates/ARCHITECTURE.md) — layers, patterns, data flow
4. [CONVENTIONS.md](assets/templates/CONVENTIONS.md) — naming, formatting, error handling, imports
5. [INTEGRATIONS.md](assets/templates/INTEGRATIONS.md) — external APIs, databases, auth, monitoring
6. [TESTING.md](assets/templates/TESTING.md) — frameworks, file organization, mocking strategy
7. [CONCERNS.md](assets/templates/CONCERNS.md) — tech debt, bugs, security risks, perf bottlenecks

## Focus Area Mode

Run the full scan and intent review. Complete requested documents first; keep required sections in the others, marking unresearched material `[TODO]`.

## Guardrails

- Trace every claim to files, config or terminal output. Give each document a short evidence list with concrete paths. Mark unknowns `[TODO]` and decisions requiring team intent `[ASK USER]`.
- Verify README claims against current source. Don't infer layers from labels, frameworks from filenames or a database from `dbUrl`; check manifests and implementation.
- Ignore generated conventions in `dist/`, `build/`, `generated/`, `.next/`, `out/` and `__pycache__/`.

## Gotchas

- A root `package.json` may contain only workspace wiring. Check `workspaces`, `packages/` and `apps/`; map each package's runtime, dependencies and conventions separately.
- Resolve aliases like `@/foo` through `tsconfig.json` `paths` before mapping imports.
- Find required config in `.env.example`, `.env.template` or `.env.sample`, not secret values.
- Separate runtime dependencies (`dependencies`, `[tool.poetry.dependencies]`) from `devDependencies` such as linters and test tools.
- In `CONCERNS.md`, note high-churn files from recent git history. Separate test TODOs (`test/`, `tests/`, `__tests__/`, `spec/`) as coverage gaps, not production debt.

## Validation

1. Check all seven files against the inquiry checkpoints. Require nonempty core sections and a path citation for every non-trivial claim. Spot-check two or three claims per document against cited sources.
2. Re-run `scripts/scan.py` and compare with `STACK.md`. Investigate gaps before asking about intent. Repair and repeat until all seven pass.
3. Summarize all seven, flag intent-vs-reality divergences and number every unresolved `[ASK USER]` question for resolution.

## Examples

- “Map this TypeScript monorepo for onboarding” → check workspace manifests and CI, then document each package's toolchain.
- “Architecture and testing only” → complete `ARCHITECTURE.md` and `TESTING.md` first; retain the other five with `[TODO]` gaps.

## Reference files

Use the linked scan script and inquiry checkpoints for every run, stack detection only when ambiguous, and the templates under [Outputs](#outputs) for file structure.
