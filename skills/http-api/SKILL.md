---
name: http-api
description: "Keep HTTP APIs honest: sync OpenAPI contracts with handler behavior, and write or debug end-to-end HTTP integration tests for handlers, middleware, auth, and endpoint contracts. Use when endpoints, schemas, auth, or error shapes change, or HTTP integration tests need adding or fixing."
license: GNU GPL v3
metadata:
  version: 1.4.2 # x-release-please-version
  owner: mattriley
  category: testing
  audience: general-coding-agent
  maturity: stable
  kind: task
---

# HTTP API

## Use this skill when

Change a public endpoint, reconcile OpenAPI drift, or add/debug HTTP integration tests for handlers, middleware, auth, validation, responses, or side effects.

## Do not use this skill when

Skip generic REST/OpenAPI tutorials, SDK-only generation, and internal changes without an HTTP contract or OpenAPI surface. For non-HTTP unit failures use [`testing-workflows`](../testing-workflows/SKILL.md).

## Inputs to gather

Identify method, path, visibility (public, internal, intentionally undocumented), auth, request body, success and error responses. Locate validation and generation commands (`make validate-openapi`, `swagger-cli`, codegen targets).

## First move

Read repo docs, build targets, and generators to identify the contract owner. Never assume `openapi.yaml` is hand-authored.

## Workflow

- **Spec-first:** Edit and validate the spec, then align handlers, middleware, and tests.
- **Code-first:** Change routes, handlers, types, or annotations, regenerate, then inspect the resulting contract.
- **Hybrid:** Update both authored surfaces in repo order; validate and regenerate to reconcile them.
- **HTTP tests:** Run the targeted test verbosely and inspect the actual request/response before proposing fixes. Follow `references/integration-testing-http.md` for runner, auth fixtures, DB bootstrap, and scoped reruns. See `references/integration-testing-http-examples.md` for worked cases and `references/integration-testing-http-edge-cases.md` for flaky, stateful, or generated-code traps.

## Guardrails

- Pair public behavior changes with contract updates or regeneration. If no contract exists, document the gap rather than inventing one unless asked.
- Never patch generated specs, clients, or server stubs. Update their inputs and coordinate with the code-generation workflow.

## Validation

Run available spec validation/generation and relevant integration, unit, and contract tests. Check endpoint inclusion or intentional exclusion and inspect generated and checked-in diffs for unintended changes. Report evidence that handlers, tests, and contract agree on auth, request validation, schemas, status codes, and error shapes.

## Reference files

- `references/examples.md` — drift repair and endpoint changes.
- `references/edge-cases.md` — absent/generated specs, SDK-only and non-HTTP requests.
