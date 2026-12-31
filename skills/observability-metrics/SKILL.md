---
name: observability-metrics
description: "Validate and operate application /health, /metrics, and logging behavior. Use when adding metrics, changing observability endpoint auth, or verifying deployment telemetry — not for general production debugging where telemetry health is not the question."
license: GNU GPL v3
metadata:
  version: 1.3.2 # x-release-please-version
  owner: mattriley
  category: ops
  audience: general-coding-agent
  maturity: stable
  kind: task
---

# Observability metrics

## Use this skill when

Add metrics or probes, change endpoint auth, or verify deployment reachability, logs, and telemetry health.

## Do not use this skill when

The issue is general production debugging, deployment infrastructure, or primarily secret handling or request safety (use `security-basics` for security work).

## Inputs to gather

Service port, target metric or response, and this environment's metrics auth policy and token if required.

## First move

Inspect status and body directly before blaming application logic:

```bash
curl -i http://localhost:<PORT>/health
curl -i http://localhost:<PORT>/metrics

# If metrics auth is enabled:
curl -i -H "Authorization: Bearer $AUTH_TOKEN" http://localhost:<PORT>/metrics
```

## Workflow

1. Check metric naming and label cardinality. Define the metric with the project's library (e.g. `prometheus.NewCounter`, `prometheus.NewHistogram`).
2. Register once at startup, never per request: duplicate registration can panic.
3. Instrument the relevant boundary, start the server, exercise the path, and repeat the probes.

## Guardrails

- Keep `/health` reachable by load balancers, public if needed, without exposing internal state.
- Protect `/metrics` in production via auth or reverse proxy ACL. Error rates, latency, and queue depths are sensitive.
- Scrub secrets, tokens, credential-bearing URLs, and PII at the structured logging boundary.

## Validation

Report both probes' results and auth requirements against the repo contract. Verify logs and responses respect exposure limits.

- `GET /health` (liveness/readiness): expect `200 OK`; otherwise check DB connectivity and startup logs.
- `GET /metrics`: expect `200 OK` with Prometheus text (`# HELP`, `# TYPE`) for authorized requests. On 401 check `Authorization: Bearer <token>` and `METRICS_AUTH_ENABLED`. Confirm protected requests without credentials are denied.
- Missing metric: verify startup registration and execution of the instrumented path.

## Reference files

- `references/examples.md` — expected behavior and sample responses.
- `references/edge-cases.md` — near misses and failed probes.
