---
name: knip
description: "Use when a JavaScript or TypeScript project needs Knip to find unused dependencies, exports, files, or unresolved imports; not for runtime failures or dormant-task recovery."
license: GNU GPL v3
metadata:
  category: code-quality
  audience: general-coding-agent
  maturity: stable
  kind: reference
  version: 2.0.1 # x-release-please-version
---

# Knip

## Use this skill when

Audit JS/TS reachability with Knip, explain findings, set up PR/CI checks, or preview and apply verified cleanup.

## Do not use this skill when

- Runtime or test failures → `systematic-debugging`; compiler or config errors → `tsc-error-triage` or `tsconfig-hardening`.
- Dormant or blocked task recovery → `resolve-open-loops`.
- Broader dead code, duplication, cycles, or complexity analysis → `fallow`.
- Non-JS/TS projects, generic linting, formatting, or bundle-size work.

## Inputs to gather

Identify the root, package/workspace layout, package manager, and requested outcome (report, preview, or applied fix). Check Knip config, entry points, generated files, ignores, and known false positives.

## First move

Run the narrowest useful report **before changing config or code**. Inspect unexpected entry points and unresolved imports first. Exit code 1 can mean findings; distinguish these from runtime or configuration errors.

## Workflow

1. Triage unused exports, files, dependencies, and unresolved imports separately. Verify reachability before deleting anything.
2. For noise or false positives, narrow scope or correct entry points and exclusions in config rather than adding ad hoc ignores.
3. Apply fixes only after a dry run or preview confirms the intended cleanup. Rerun Knip after each config or cleanup change and compare findings.

## Guardrails

- Broad `entry` patterns hide unused files and exports. Never make every source file an entry point.
- Knip does not replace `tsc`, a linter, security scanner, or debugger.

## Validation

- If eval tooling is available, run `python _shared/run-trigger-evals.py skills/knip/evals/trigger-queries.json --static` and `python _shared/run-functional-evals.py skills/knip/evals/evals.json --static`.

## Examples

- “Run Knip on this TypeScript monorepo before release.” → report only.
- “Preview Knip fixes and flag generated-code false positives.” → no edits.
- “Find why tests failed after yesterday's merge.” → `systematic-debugging`.

## Reference files

- [`references/cli-reference.md`](references/cli-reference.md) - command families, scope controls, and fix-preview workflow
- [`references/configuration-and-triage.md`](references/configuration-and-triage.md) - config location, workspace handling, and false-positive triage
