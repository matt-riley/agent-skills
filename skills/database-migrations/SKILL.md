---
name: database-migrations
description: "Create, apply, inspect, and recover database schema migrations after detecting the repository's migration contract, including Cloudflare D1 via Wrangler across local, preview, and remote. Use when changing persistent schema, adding indexes/constraints, or troubleshooting migration state or schema drift."
license: GNU GPL v3
metadata:
  version: 1.5.0 # x-release-please-version
  owner: mattriley
  category: data
  audience: general-coding-agent
  maturity: stable
  kind: task
---

# Database migrations

## Use this skill when

Create, apply or inspect persistent schema, index or constraint migrations, or recover stuck, partial or divergent migration state.

## Do not use this skill when

- Only D1 bindings or Wrangler environment settings drifted: use [`configuration-env`](../configuration-env/SKILL.md).
- The request is greenfield schema design without a migration workflow, query/repository work without schema changes, or a backfill or repair without a migration artifact.

## Inputs to gather

Migration directory, tool, dialects, target environments, downstream generators and create/apply/status/recovery commands from the Makefile, README, tool config or CI.

## First move

Before suggesting commands or edits, inspect existing migrations for forward-only vs reversible history and generated vs hand-authored sources. Check Wrangler for `d1_databases`.

## Workflow

**Cloudflare D1:** Use `references/cloudflare-d1-migrations.md` instead of the generic steps. D1 is forward-only (no `down`); local, preview and remote have independent state.

- Config and promotion order: `references/cloudflare-d1-migrations-contract-and-promotion.md`.
- Baselines, imports and stuck ledgers: `references/cloudflare-d1-migrations-recovery-and-imports.md`.
- Query or binding lookalikes: `references/cloudflare-d1-migrations-boundaries-and-false-positives.md`.

**Other tools:**

1. Prefer `make migrate-*`, `task migrate:*` or repo scripts over direct `goose`, `flyway`, `liquibase` or `alembic` commands.
2. Inspect status/history for applied, pending, failed or partial migrations. Flag environment differences before changing state.
3. Scaffold per repo convention. Implement both directions where required; for forward-only history, recover with a new corrective migration. For generated artifacts, edit the declared source and run the generator.
4. Apply through the repo entrypoint when requested.

## Outputs

Report the contract, commands, migration artifacts and per-environment status with downstream check results.

## Guardrails

- Never rewrite applied migrations or assume rollback support. Use history tooling before manual schema repair.
- Check SQL against each dialect; SQLite-safe isn't necessarily Postgres-safe. Include new files in any build packaging or runtime embedding.

## Validation

Verify expected applied or pending state, regenerate schema consumers such as `sqlc` and run the relevant schema checks and tests.

## Reference files

- Read `references/examples.md` when you need phrasing examples for new migrations or migration-state recovery.
- Read `references/edge-cases.md` when the repo uses generated migrations, forward-only history, or environment-specific recovery rules.
