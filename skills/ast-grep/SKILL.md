---
name: ast-grep
description: "Use when you need ast-grep structural search, linting, or safe codemod rewrites, especially for requests that mention ast-grep, sg, codemod, rule files, or syntax-aware edits instead of plain-text search."
license: GNU GPL v3
metadata:
  version: 2.0.1 # x-release-please-version
  category: workflow
  audience: general-coding-agent
  maturity: draft
  kind: task
---

# ast-grep

## Use this skill when

Use `ast-grep` for syntax-aware search, lint rules and previewable codemods, including explicit `sg` requests.

## Do not use this skill when

Use `rg`/`glob` for literals or paths, `reverse-prompt` for an underspecified brief, `systematic-debugging` for root cause and `test-driven-development` for behavior-first changes.

## Inputs to gather

Confirm mode (search, lint, rewrite), languages, paths, structural pattern, exclusions and human-readable or JSON output. For rewrites, identify the replacement or existing rule file.

## First move

Build a narrow search preview from [command patterns](references/command-patterns.md). Specify language and path; inspect representative matches before widening scope. If intent is ambiguous, stay in search mode.

## Workflow

1. For linting, test the rule invocation. For rewrites, preview `-r` or `ast-grep scan --rule` with the same constraints.
2. Apply only after a clean preview with explicit exclusions for generated, vendored and build directories such as `dist`.
3. Review the diff against the [safety checklist](references/safety-and-review.md). Watch for parser mismatches, overlapping passes, encoding changes and formatting churn. Roll back noisy edits and tighten scope or pattern before retrying.

## Outputs

Report the command or tested rule, matched scope, exclusions and rollback/retry decisions. Show only intended structural changes in the diff.

## Guardrails

Never run unconstrained rewrites. Use repo-relative paths and the full `ast-grep` binary name unless local shell compatibility requires `sg`. Helper automation is optional.

## Validation

Verify command language, scope and output format before applying. Check support links. Smoke-test routing: a TypeScript rewrite of `obj.val && obj.val()` to `obj.val?.()` qualifies; finding that exact text does not.

## Examples

- Search `src/` for `console.log($X)` with `--lang ts` and return JSON.
- Preview `var code = $PAT` before rewriting to `let code = $PAT` in JavaScript.

## Reference files` exists and is linked.
- Smoke-test description-level routing with one trigger and one near-miss:
  - should trigger: `Use ast-grep to rewrite obj.val && obj.val() to obj.val?.() in TypeScript, preview first`
  - should not trigger: `Find the exact string "obj.val && obj.val()" in this repository.`

## Examples

- `Use ast-grep to search for \`console.log($X)\` in \`src/\` with \`--lang ts\` and return JSON output.`
- `Use ast-grep to rewrite \`var code = $PAT\` to \`let code = $PAT\` in JavaScript after previewing matches.`
- `Use ast-grep to rewrite \`obj.val && obj.val()\` to optional chaining in TypeScript after a narrow preview.`

## Reference files

- [`references/command-patterns.md`](references/command-patterns.md) - search/rewrite command templates and scoped usage patterns
- [`references/safety-and-review.md`](references/safety-and-review.md) - review checklist, rollback flow, and failure-mode handling
- [`assets/examples.md`](assets/examples.md) - trigger and near-miss prompt matrix for activation tuning
- [`scripts/scaffold-ast-grep-command.mjs`](scripts/scaffold-ast-grep-command.mjs) - optional helper to scaffold portable ast-grep commands
