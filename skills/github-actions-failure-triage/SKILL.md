---
name: github-actions-failure-triage
description: "Diagnose failing GitHub Actions runs, jobs or checks from hosted logs, or reproduce a specific job locally with act and Docker before pushing."
license: GNU GPL v3
metadata:
  version: 1.3.2 # x-release-please-version
  category: ci
  audience: general-coding-agent
  maturity: stable
  kind: task
---

# GitHub Actions failure triage

## Use this skill when

An existing workflow fails, a matrix leg regresses, or the user wants a targeted local run with `act`.

## Do not use this skill when

The goal is CI design or migration, a security audit, review-comment resolution, watching checks, worktree setup or changing admin policy.

## Inputs to gather

Run URL, attempt, head SHA, ref, event, workflow, job, failing step and matrix values. For local-only requests, start from the specified revision and job.

## First move

Read the failed step and preceding setup logs at the failing SHA. If only a local run is requested, inspect the workflow before executing it. Do not edit until you have concrete failure evidence.

## Workflow

1. Trace the step to its workflow, called action, reusable workflow or repository script at that revision. Compare a working run or matrix sibling. Classify the failure using `references/failure-buckets.md`.
2. Check both ends of a handoff: artifact name/path, cache key, `needs` outputs, or caller inputs and callee contract. Distinguish project failures from YAML, runner, permissions, concurrency and trigger issues.
3. **Local repro** when requested or useful: check Docker, `act` and `action-validator`. Lint the workflow first. Target only the matching event, workflow, job and matrix leg (see `references/act-command-patterns.md`). Capture the first failing step and compare its error with hosted evidence. Stop on divergence; document hosted-only services, runner labels, protected environments or policy gaps.
4. Explain the cause and, if requested, patch only the failing path. For transient failures, rerun only when it would distinguish hypotheses. Hand off admin-only changes with the evidence and exact next action.

## Guardrails

Never run untrusted workflow code with local credentials or privileged access. Use isolated placeholder inputs; never collect or print secrets. Do not force local reproduction when the user requested a direct fix with sufficient evidence. Distinguish new, pre-existing and flaky failures.

## Validation

- Repeat the identical local command after a patch. Re-lint each changed workflow with `action-validator` or `actionlint` and run relevant project checks.
- Verify the original job on the new SHA when authorized. Report local and hosted results separately, including unavailable tools, missing evidence and next steps. Use `assets/triage-summary-template.md` and include the exact repro command.

## Examples

- "Why does only node-20 fail after the cache change?"
- "Reproduce the pull_request lint-and-test job with act before I push."

## Reference files


- [`references/evidence-checklist.md`](references/evidence-checklist.md) - intake fields and evidence to gather before editing
- [`references/failure-buckets.md`](references/failure-buckets.md) - common failure categories, symptoms, and first checks
- [`references/debug-and-escalation.md`](references/debug-and-escalation.md) - when to rerun, enable extra debugging, or hand off
- [`references/triage-scenarios.md`](references/triage-scenarios.md) - compact scenario matrix for validation and fast bucket recognition
- [`assets/triage-summary-template.md`](assets/triage-summary-template.md) - concise format for reporting root cause, fix, validation, and blockers
- [Local commands](references/act-command-patterns.md) for event, job and matrix selection.
