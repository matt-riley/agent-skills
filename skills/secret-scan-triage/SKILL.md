---
name: secret-scan-triage
description: Use when secret scanning with gitleaks reports findings that need fast triage, containment, and false-positive adjudication before code changes or merges continue.
license: GNU GPL v3
metadata:
  version: 1.0.2 # x-release-please-version
  category: workflow
  audience: general-coding-agent
  maturity: draft
  kind: task
---

# Secret scan triage

## Use this skill when

A hook, CI job, or manual `gitleaks` scan flags possible credentials, including fixtures or synthetic tokens.

## Do not use this skill when

- There's no finding, or the task is general hardening or scanner replacement. Route unrelated dependency or policy redesign to `agent-governance`.
- Production exposure or response beyond the repo requires the incident owner or platform process.

## Inputs to gather

Record rule ID, file, line, fingerprint, commit range, and source (tracked code, history, generated output, or fixture). Check baseline and allowlist policy, branch visibility, and containment already performed.

## First move

Reproduce with the repo's `gitleaks` mode and a repeatable command. Classify each hit as confirmed secret, probable secret, or probable false positive. Contain the first two before tuning exceptions.

## Workflow

1. **Confirmed or probable secret:** arrange external revocation or rotation first. Remove from code and history as policy requires. Use approved secret storage or replace fixture values with non-sensitive data.
2. **Probable false positive:** verify provenance and document the evidence. Scope any exception as narrowly as possible by rule, file, or fingerprint.
3. Return a redacted table of findings, dispositions, repo changes, and outstanding external actions with rotation or revocation owners.

## Guardrails

Never paste raw secrets into chat, commits, or docs. “Looks fake” isn't evidence. Never disable a whole rule to unblock a branch.

## Validation

Repeat the same scan. Require clean results or only narrow, documented, evidence-backed exceptions. Run repo checks for touched files.

## Examples

- CI flags two files: contain the suspected live key before investigating the fixture.
- A hook flags a synthetic token: prove its origin before allowing that fingerprint.

## Reference files

- [`references/gitleaks-triage-patterns.md`](references/gitleaks-triage-patterns.md) - repeatable disposition patterns for real leaks, probable leaks, and false positives
