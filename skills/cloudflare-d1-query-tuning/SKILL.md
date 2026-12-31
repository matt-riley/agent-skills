---
name: cloudflare-d1-query-tuning
description: "Tune slow Cloudflare D1 queries and D1-backed repository access without schema or migration changes. Use for N+1 access, over-fetching, pagination, or runtime D1 query-shape issues."
license: GNU GPL v3
metadata:
  version: 1.3.2 # x-release-please-version
  owner: mattriley
  category: data
  audience: general-coding-agent
  maturity: stable
  kind: task
---

# Cloudflare D1 query tuning

## Use this skill when

Tune a Worker’s D1 query or adapter for slow scans, N+1 access, over-fetching or application-side filtering and pagination without schema changes.

## Do not use this skill when

- Schema, index, constraint or migration work → `database-migrations`.
- Binding setup, `preview_database_id` or Wrangler environment drift → `configuration-env`.
- Non-D1 query or adapter work → `repository-adapters`.
- The goal is caching, HTTP contracts or service behavior.

## Inputs to gather

Trace the slow request to the repository method and SQL or query builder. Gather representative parameters, expected result shape, logs or timings, execution wrappers and affected tests.

## First move

Before measuring or editing, read `wrangler.toml`, `wrangler.json` or `wrangler.jsonc`. Identify the exact `d1_databases` binding, `database_name` and affected environment (`--local`, `--preview` or `--remote`).

## Workflow

1. Reproduce the slow path there before proposing a rewrite. Prefer repo wrappers over raw `wrangler d1 execute`; capture `EXPLAIN QUERY PLAN` where feasible.
2. Match the fix to the work observed:
   - Over-fetching or post-processing: narrow `SELECT *` projections; push filtering, ordering, limits and aggregation into SQL.
   - N+1 lookups or repeated existence checks: consolidate queries with set-based fetches or `EXISTS`. Reuse prepared statements, batches or transactions where they reduce round trips.
   - Offset-heavy pagination: inspect how much work each page requires without changing pagination semantics.
3. Check D1/SQLite limits (FTS, JSON functions, virtual tables) only if relevant. Regenerate affected generated queries as the repo requires.

## Outputs

Report binding, environment, method, query change and before/after evidence, including plans when available.

## Guardrails

- Preserve result shape and semantics. Keep D1 details at the query/adapter boundary; pair with `repository-adapters` for domain-interface constraints.
- Never recommend or make schema, index or migration changes here. If that constraint blocks the real fix, say so, stop and hand off to `database-migrations`.
- Local timings do not establish preview or remote behavior.

## Validation

Rerun the same path with comparable parameters in the affected environment. Compare plans, rows touched, post-filtering and round trips, not just latency. Confirm less work, equivalent results and passing repository tests or affected checks.

## Examples

- Collapse per-row D1 lookups in a Worker loop.
- Narrow a pagination query without changing the returned page.

## Reference files

- Read `references/inspection-and-rewrite.md` when you need D1-specific repro commands, `EXPLAIN QUERY PLAN` usage, or a checklist of no-schema rewrite wins.
