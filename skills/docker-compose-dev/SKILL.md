---
name: docker-compose-dev
description: "Run a service stack locally using Docker Compose for prod-like development (e.g. PostgreSQL + app). Use when you need a real DB backend, multi-service integration, or want to reproduce production-like behavior locally."
license: GNU GPL v3
metadata:
  version: 1.4.0 # x-release-please-version
  owner: mattriley
  category: ops
  audience: general-coding-agent
  maturity: stable
  kind: task
---

# Docker Compose dev stack

## Use this skill when

Local reproduction, integration or E2E tests need real services, or Compose startup order, app/DB connectivity or environment wiring is failing.

## Do not use this skill when

Use `configuration-env` for env validation alone. Prefer stubs, in-memory dependencies or an existing lighter test path when real services aren't needed. Production orchestration is out of scope.

## Inputs to gather

Compose services and dependencies, `.env.example`, required credentials, migration/seed automation, app port and health endpoint.

## First move

If the repo has no Compose files, stop and report that. Don't invent a stack.

Only if `.env` is missing, run `cp .env.example .env` and fill in credentials. Update `DATABASE_URL` and other connection strings to match. Never commit `.env`.

## Workflow

```bash
make docker-compose-up            # or: docker compose up -d
make docker-compose-ps            # or: docker compose ps
make docker-compose-logs          # or: docker compose logs -f
```

`docker compose up` doesn't itself migrate the DB. Once services are ready, run `make migrate-up` and required seeds unless the stack already applies them.

On failure, isolate the unhealthy service and check config, volumes and ports:

- Immediate crash: `docker compose logs app`.
- Connection refused: gate app startup on DB health with `depends_on` and a health check.
- Migration failure: verify DB reachability and `DATABASE_URL` against `.env`.

## Guardrails

Preserve volumes by default. After verification, use `make docker-compose-down` to stop and remove containers. **`docker compose down -v` destroys persistent data**; use only for an intentional full reset.

## Validation

Confirm expected services in `docker compose ps`, check logs and verify migrations/seeds. Run `curl http://localhost:<PORT>/health` or the repo probe, then exercise the requested API, worker or UI path against real services. Repeat after fixes.

## Outputs

Report stack and setup status, probe and integration results, and whether teardown preserved or deliberately removed volumes.
