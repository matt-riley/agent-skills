---
name: repository-adapters
description: "Implement or modify database repository adapters. Use when adding adapter methods, changing queries, or mapping database errors while preserving domain boundaries."
license: GNU GPL v3
metadata:
  version: 1.3.2 # x-release-please-version
  owner: mattriley
  category: data
  audience: general-coding-agent
  maturity: stable
  kind: task
---

# Repository adapters

## Use this skill when

Change repository methods, queries, DB-to-domain error mapping, or dialect support behind a domain interface.

## Do not use this skill when

- Schema migration → `database-migrations`.
- Cloudflare D1 runtime query performance without schema changes → `cloudflare-d1-query-tuning`.
- Changes are confined to services, handlers, or HTTP contracts.

## Inputs to gather

Locate the domain interface (`repository.go`), every implementing adapter (`sqlite.go`, `postgres.go`, etc.), required vs optional dialects, and generator (sqlc, gorm gen, etc.) and command.

## First move

Change the query source (SQL or ORM definition) for each affected dialect. Regenerate through the repo's normal target (`make generate`) before updating adapters.

## Workflow

1. Call the new or changed queries from each adapter. Keep the interface in the domain; handlers depend on it, never on dialect-specific methods.
2. Map errors at the adapter boundary:

| DB error                        | Domain error                                                  |
| ------------------------------- | ------------------------------------------------------------- |
| Uniqueness/constraint violation | `ErrDuplicate` or equivalent                                  |
| No rows / not found             | `ErrNotFound` or equivalent                                   |
| Unknown DB error                | Wrap with context: `fmt.Errorf("operation context: %w", err)` |

3. Add or update adapter tests for changed behavior and error mapping.

## Guardrails

- Never hand-edit generated query files.
- Preserve the error chain with `%w` for `errors.Is` / `errors.As`. Never expose DB-specific errors to callers or raw DB strings in responses or logs; they may contain sensitive data.

## Validation

Run generation checks and `make test` (unit and adapter tests). Report results: SQLite or the required primary DB must pass; optional dialects must skip cleanly when unavailable. Confirm all adapters still implement the shared interface and no raw errors leak.

## Reference files

- `references/examples.md` — expected behavior and sample responses.
- `references/edge-cases.md` — near misses and failed checks.
