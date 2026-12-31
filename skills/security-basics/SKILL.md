---
name: security-basics
description: "Apply security and privacy guardrails to application code. Use when touching authentication, secrets, sensitive endpoint exposure, or logging of credentials/PII — not for general request-handling changes without a security dimension."
license: GNU GPL v3
metadata:
  version: 1.3.2 # x-release-please-version
  owner: mattriley
  category: security
  audience: general-coding-agent
  maturity: stable
  kind: task
---

# Security basics

## Use this skill when

A change affects auth, sessions, secrets, input or header trust, CORS, cookies, sensitive routes, or telemetry that could expose credentials or PII.

## Do not use this skill when

There's no security-sensitive change, the deliverable is a formal threat model, pen-test plan, or compliance artifact, or a narrower skill covers it (`configuration-env` for secret plumbing).

## Inputs to gather

Get the diff, deployment tier, HTTPS setup, and proxy or load-balancer topology.

## First move

Trace each changed input and credential from entry through authorization to responses, logs, and telemetry.

## Workflow

Apply this checklist at each affected boundary. Flag violations and propose minimal fixes that preserve intended behavior.

- [ ] **Auth:** load tokens, passwords, and API keys from environment variables or a secrets manager. Fail startup if required auth config is missing.
- [ ] **Input:** validate client-supplied shape, type, length, and format.
- [ ] **Client IP:** trust `X-Forwarded-For` or `X-Real-IP` only from a known, controlled proxy that strips or overwrites incoming forwarding headers. Rate-limit on the real client IP.
- [ ] **Exposure:** protect admin, metrics, and debug routes with auth middleware, network ACLs, or both. Public `/health` and status responses must hide internal state, versions, and stack traces.
- [ ] **CORS and cookies:** set explicit production `Allowed-Origins`. Never use `*` with cookies or `Authorization`. Behind HTTPS set `SameSite=Strict` and `Secure`.

## Guardrails

- Never hardcode secrets, including in test fixtures.
- Scrub credentials, tokens, and PII at the structured logging boundary. Never log auth headers, session cookies, or full URLs that may contain credentials.
- Keep stack traces, DB errors, and internal paths out of error responses and logs.

## Validation

Test authorization failures, malformed inputs, sensitive route access, and cross-origin and cookie behavior where relevant. Inspect logs and public responses for private data or sensitive endpoint output. Report findings, fixes, check evidence, and residual risk.

## Reference files

- Read `references/examples.md` when you need concrete user utterances, expected behaviour, or a model answer shape to mirror.
- Read `references/edge-cases.md` when the request is a near miss, partially matches this skill, or the first attempt fails.
