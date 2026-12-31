---
name: code-generation
description: "Run and troubleshoot repository code generation after detecting the generator contract. Use when schema, query, spec, or template inputs changed, or generated output may be stale."
license: GNU GPL v3
metadata:
  version: 1.4.2 # x-release-please-version
  owner: mattriley
  category: generation
  audience: general-coding-agent
  maturity: stable
  kind: task
---

## Use this skill when

SQL, proto, OpenAPI, templates or generator config changed; builds suggest stale or missing generated types; or output ownership is unclear.

## Do not use this skill when

Skip conceptual questions, from-scratch spec design and unrelated failures without generator-backed changes or stale-output symptoms.

## Inputs to gather

Map changed inputs to their generators, pinned versions, canonical commands, output paths and validation checks.

## First move

Inspect build docs, CI and `.gitignore` before regenerating or committing. Determine **per generator** whether outputs are tracked, ignored locally or rebuilt only in CI/runtime.

## Workflow

1. Prefer repo wrappers (`make generate`, `task generate`, checked-in scripts). Otherwise locate the exact CLI invocation (`sqlc generate`, `templ generate`, `buf generate`, `protoc`).
2. Regenerate for changed inputs or clear stale-output evidence. Run only affected generators unless the canonical wrapper runs them together.
3. For tracked output, inspect the diff and keep expected changes with their inputs. For ignored or CI/runtime output, regenerate locally only as needed for validation; don't commit artifacts unless the repo explicitly requires snapshots.
4. For missing tools or surprising diffs, check source inputs, config and tool-version drift. Install or invoke the pinned version the repo expects.

## Outputs

Report commands, output policy, resulting changes or clean status and follow-on check results.

## Guardrails

Never hand-edit generated files; fix inputs or configuration. Don't assume `make generate` exists, covers every generator or implies tracked output.

## Validation

Confirm generation succeeded. Run the repo's diff, cleanliness or `check-generated` check. Verify expected tracked changes and no accidentally staged ephemeral files, then build/test the affected area.

## Reference files

- Read `references/examples.md` when you need examples of stale-generation diagnosis or "regenerate before test" prompts.
- Read `references/edge-cases.md` when the repo's committed-vs-ephemeral generation contract is unclear.
- [`scripts/check-generated.sh`](scripts/check-generated.sh) — run with `--help` for a deterministic generation + diff check for committed-output workflows.
