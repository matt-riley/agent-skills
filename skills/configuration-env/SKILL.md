---
name: configuration-env
description: "Configure applications safely through environment variables, .env files, and repo-owned runtime config such as Wrangler bindings. Use for startup failures, environment drift, or deployment bootstrap."
license: GNU GPL v3
metadata:
  version: 1.3.2 # x-release-please-version
  owner: mattriley
  category: ops
  audience: general-coding-agent
  maturity: stable
  kind: task
---

# Configuration and environment

## Use this skill when

Startup fails, a deployment needs secrets wired, or environments disagree about variables or runtime bindings (including Cloudflare Workers).

## Do not use this skill when

- Auth, sensitive exposure or request safety is the issue: `security-basics`.
- Multi-service startup, not config loading, is the blocker: `docker-compose-dev`.
- The task is secret rotation policy or cloud IAM design.
- D1 schema, migration files or schema state must change: `database-migrations`.

Pair with `rpi-workflow` only for larger multi-phase changes.

## Inputs to gather

Startup error, target runtime (shell, CI, container), config loader, `.env.example` or README, binding files and startup probe.

## First move

Compare required names against the effective configuration. Real environment variables override local `.env`; `.env.example` documents the contract and is never loaded. Without one, take names from the config loader or README; never invent them.

## Workflow

1. Separate startup requirements from optional feature flags. Check `DATABASE_URL`, auth secrets, `ALLOWED_ORIGINS` (comma-separated), `SECURE_COOKIES` and `COOKIE_DOMAIN` against the repo's names.
2. Trace drift to the loader, Compose environment, secret mounts or missing bindings (such as `d1_databases`) in `wrangler.toml`, `wrangler.json` or `wrangler.jsonc`.
3. Fix only the mismatched source or wiring. Document production requirements. For a missing local file:

```bash
cp .env.example .env
# edit .env with real values for your environment
```

## Guardrails

- Use real env vars or a secrets manager in production and CI, never `.env`. Git-ignore `.env`; commit only `.env.example`. Never hardcode secrets in source or tests.
- Fail startup on missing required config, not the first request.
- With credentials or cookies, list explicit origins, never `ALLOWED_ORIGINS=*`. Enable secure cookies over HTTPS. Require auth for sensitive endpoints such as metrics and admin.

## Validation

Restart and probe the service using the repo equivalents of:

```bash
make build && ./bin/server
curl http://localhost:<PORT>/health
```

If there is no `/health` endpoint, use the closest existing startup check. Confirm healthy startup and failure without required variables.

## Outputs

Report the drift, minimal fix and probe result, or name the missing variables or bindings blocking startup.

## Reference files

- [`scripts/check-config.sh`](scripts/check-config.sh) — run with `--help` for a repeatable config check.
