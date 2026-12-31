---
name: ci-images
description: "Validate CI checks locally and manage Docker image publishing workflows. Use when changing build inputs (generated code, formatting, tests), preparing a release, or verifying that image tags are correct."
license: GNU GPL v3
metadata:
  version: 1.3.2 # x-release-please-version
  owner: mattriley
  category: ci
  audience: general-coding-agent
  maturity: stable
  kind: task
---

# CI images

## Use this skill when

Check local CI parity before pushing, investigate local drift or verify Docker release readiness, triggers and tags.

## Do not use this skill when

Route a failing Actions run to `github-actions-failure-triage`. Skip application-only changes without build or release impact.

## Inputs to gather

Read the CI workflow, documented local targets, Dockerfile, build context and release tagging conventions.

## First move

Map each CI stage to its local equivalent. Run in CI order, fixing the first failure before continuing.

## Workflow

| CI check                  | Local command                              |
| ------------------------- | ------------------------------------------ |
| Generated code up-to-date | `make generate` (or your code-gen command) |
| Formatting                | `make fmt` (or `gofmt -l .`)               |
| Static analysis           | `make vet` (or `go vet ./...`)             |
| Tests                     | `make test`                                |

1. After generation, confirm `git diff` is clean for generated output. Verify the rest of the tree contains only intended changes.
2. Before release, run applicable schema checks (`make validate-openapi` or equivalent) and any repo readiness script such as `scripts/release-readiness.sh`.
3. For images, match the Dockerfile and build context to the publishing workflow and run the local image build where applicable.

## Outputs

Report stage results, the first blocker or readiness status, generated-file freshness and the verified release trigger and tags.

## Guardrails

- Never publish from a dirty tree or with stale or uncommitted generated output. Local parity does not replace authoritative remote CI.
- Readiness checks stop at reporting. Only trigger or document publishing when requested and after local parity and a clean tree.

## Validation

Verify the actual trigger (tag, GitHub Release publish or manual `workflow_dispatch`) and intended tags: exact `vX.Y.Z`, floating `X.Y` and `X`, and `latest` pointing to the newest release.

## Reference files

- Read `references/examples.md` when you need concrete user utterances, expected behaviour, or a model answer shape to mirror.
- Read `references/edge-cases.md` when the request is a near miss, partially matches this skill, or the first attempt fails.
- [`scripts/release-readiness.sh`](scripts/release-readiness.sh) — run with `--help` for a parameterised release-readiness check.
