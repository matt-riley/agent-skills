---
name: api-smoke-validation
description: "Use when running quick, repeatable API smoke tests after changes with hurl, including auth, status-code, response-shape, endpoint sanity, and pre-integration health checks."
license: GNU GPL v3
metadata:
  version: 1.1.1 # x-release-please-version
  category: workflow
  audience: general-coding-agent
  maturity: draft
  kind: task
---

# API smoke validation

## Use this skill when

Run quick, repeatable `hurl` checks after HTTP handler, routing, auth or payload changes, before heavier integration tests.

## Do not use this skill when

Skip contract, load and deep integration testing. Route behavior-first implementation to `test-driven-development` and non-HTTP workflow failures to `github-actions-failure-triage`. Without a runnable API, report a blocker.

## Inputs to gather

Confirm target environment, base URL, endpoint methods, expected responses and safe test credentials (token, API key or session cookie).

## First move

Select the fewest requests covering health and changed behavior: a core read, write or protected path as needed.

## Workflow

1. Reuse or add focused `hurl` scenarios. Assert explicit status codes, critical headers and minimal stable body fields.
2. Parameterize environment values through variables or env files. Run `hurl` against the intended target and capture the first failure before expanding coverage.
3. Fix the smallest exposed API issue and rerun until stable. For setup failures, report the blocker and preserve reusable scenarios.

## Outputs

Return the smoke files, repeatable local or CI command, first failure evidence and any fixes.

## Guardrails

Never hardcode credentials. Prefer deterministic fixtures and idempotent requests; keep end-to-end coverage separate.

## Validation

Report a pass only after running the suite against the intended environment. Check health and changed-path assertions and run repository checks for touched files.

## Examples

- Compare unauthenticated and authenticated `/v1/profile` responses after middleware changes.
- Check `POST /orders` and `GET /orders/:id` after request-body validation changes.

## Reference files

- [`references/hurl-smoke-patterns.md`](references/hurl-smoke-patterns.md) - practical request/assertion patterns for stable smoke coverage
