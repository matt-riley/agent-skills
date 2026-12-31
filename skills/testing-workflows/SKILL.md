---
name: testing-workflows
description: "Write, run, and debug Go tests, unit and integration, and diagnose Go build, toolchain, and CI-parity failures (GOROOT/GOTOOLDIR overrides, govulncheck stdlib findings, TempDir race flakes, local-green CI-red). Use when adding test coverage, debugging test failures, or when go build or CI fails for environmental reasons."
license: GNU GPL v3
metadata:
  version: 1.4.0 # x-release-please-version
  owner: mattriley
  category: testing
  audience: general-coding-agent
  maturity: stable
  kind: task
---

# Testing workflows

## Use this skill when

Add or debug Go unit and integration tests, diagnose build or toolchain failures, or explain why CI fails on a locally green change.

## Do not use this skill when

Use `http-api` for endpoint contracts and auth assertions, `code-generation` first for stale generated inputs, and `database-migrations` for schema changes. Use `go-error-patterns` for error-type design, `systematic-debugging` when the cause could lie outside Go code, and `implementation-review` for merge readiness.

## Inputs to gather

Identify the test or module, repo entrypoint (`make test`, `go test`, or CI target), and live DB and credential requirements.

## First move

Run the narrowest relevant target and capture the failure. If schema, query, or template files changed, run `make generate` before `make test`.

## Workflow

```bash
make test                           # all tests (may generate first)
make test-unit                      # unit tests
make test-integration               # integration tests
go test -v -run TestName ./pkg/...  # single test, verbose
```

### Debugging failures

1. **Build, toolchain, or CI-only:** follow `references/go-build-and-test.md` before editing tests.
2. **Generated package won't compile:** run `make generate` and retry.
3. **Single failure:** isolate with `go test -v -run TestName ./path/to/pkg`.
4. **DB failure:** verify `DATABASE_URL` is set and migrations applied.
5. **Flakes or order dependence:** look for shared mutable state and `TempDir` cleanup races.

### Feature coverage

- Domain/service: table-driven validation and business rules.
- Repository: persistence against a real or in-memory DB.
- HTTP handlers: status codes, auth enforcement, and request/response shapes with `http-api`.

## Guardrails

New features need tests before merge. Isolate cases so order doesn't matter. Repository tests must work with at least one DB; skip unavailable optional DBs rather than failing.

## Validation

Rerun the isolated test after each suspected fix, then the broader repo target before claiming readiness. Report reproduction, diagnosis, changed behavior covered, and both results.

## Reference files

- [`references/go-build-and-test.md`](references/go-build-and-test.md) — toolchain overrides, version mismatches, `govulncheck` stdlib findings, and CI-parity diagnosis
