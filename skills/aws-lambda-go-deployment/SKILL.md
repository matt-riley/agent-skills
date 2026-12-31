---
name: aws-lambda-go-deployment
description: "Use when deploying or debugging Go-based AWS Lambda packaging, bootstrap, runtime, or handler issues — not when the main failure is SAM stack wiring, IAM OIDC auth, or a generic GitHub Actions run failure."
license: GNU GPL v3
metadata:
  version: 3.0.0 # x-release-please-version
  category: workflow
  audience: general-coding-agent
  maturity: draft
  kind: task
---

# AWS Lambda Go deployment

## Use this skill when

Diagnose Go Lambda build targets, zip layout, startup, handlers or invocation wiring.

## Do not use this skill when

Hand off as soon as the primary failure is:

- SAM YAML, CloudFormation rollback, IAM wiring or OIDC `AccessDenied` on `sts:AssumeRole` or `sts:AssumeRoleWithWebIdentity` → [`sam-cloudformation`](../sam-cloudformation/SKILL.md).
- Go compilation or tests before packaging → [`testing-workflows`](../testing-workflows/SKILL.md).
- Workflow structure or runner behavior → [`github-actions-failure-triage`](../github-actions-failure-triage/SKILL.md).

## Inputs to gather

Get the exact Lambda, SAM or CloudWatch error, build path (`sam build`, Makefile or manual `go build` and zip), build logs, deployed architecture, runtime and `Handler` config.

## First move

Locate the first failing stage: build, package layout, runtime startup or event wiring. Match the executable name and target architecture to the runtime before changing code.

## Workflow

1. Use `provided.al2` or `provided.al2023`, never deprecated `go1.x` for new or repaired deployments.
2. Build for Linux via `sam build --use-container` or cross-compile with `GOOS=linux GOARCH=amd64` (`GOARCH=arm64` for Graviton). Never ship a native macOS binary.
3. Inspect the zip or `.aws-sam` output for executable permissions and path. Name zipped custom-runtime binaries `bootstrap`; where a SAM handler path is used instead, match `Handler` to the deployed executable.
4. For invocation failures, check CloudWatch Logs for `INIT_START` and `START` before blaming application code. Only after confirming boot, inspect Function URL or API Gateway wiring, payload shape, template event definitions and downstream responses.

## Outputs

Report the failing stage, evidence and smallest build, runtime, artifact or event correction, or name the owning skill.

## Guardrails

Don't widen packaging fixes into stack, trust-policy or CI repair. Investigate cross-account deployment, provisioned concurrency and aliases only when implicated.

## Validation

Rerun the narrowest build or packaging command. Recheck runtime, architecture and artifact layout before redeployment. For deployed functions, verify startup in CloudWatch.

## Examples

- Exec-format error after moving to arm64 → check `GOARCH` and zip contents.
- Function URL errors → prove startup before debugging events.
- AssumeRole failure before deployment → hand off without inspecting function logs.

## Reference files

- [`references/packaging-checklist.md`](references/packaging-checklist.md) - quick checks for Linux cross-compilation, runtime choice, artifact naming, and route-away cues.
