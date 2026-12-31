---
name: github-actions-security-audit
description: "Use when auditing or hardening GitHub Actions workflows against ten CI risks, including untrusted triggers, token permissions, cache poisoning, secret exposure and release supply-chain attacks. Not for failing-run diagnosis."
license: GNU GPL v3
metadata:
  version: 1.1.0 # x-release-please-version
  category: ci
  audience: general-coding-agent
  maturity: draft
  kind: task
---

# GitHub Actions security audit

## Use this skill when

Audit or harden GitHub Actions workflows against the ten CI attack vectors below.

## Do not use this skill when

Use [`github-actions-failure-triage`](../github-actions-failure-triage/SKILL.md) for failing runs or local `act` reproduction, [`security-basics`](../security-basics/SKILL.md) for application controls and [`secret-scan-triage`](../secret-scan-triage/SKILL.md) for scanner alerts. Exclude speed, cost and runner selection.

## Inputs to gather

Inventory `.github/workflows/`, local composite actions and readable external reusable workflows. Record triggers, fork access, token permissions, secrets beyond `GITHUB_TOKEN`, publish jobs, Enterprise Server and third-party caches.

## First move

Audit secret-bearing, write-enabled and release jobs first, then cover the rest.

## Workflow

1. Inventory the workflows, composite actions, and called reusable workflows. Note triggers, effective `permissions:` for each job, and secret references.
2. Walk the ten vectors in [`references/ten-vectors.md`](references/ten-vectors.md) against every workflow. For each vector, record pass, finding, or not checked, with the file and line.
3. Give extra attention to vectors 9 and 10 in secret-bearing jobs:
   - **Vector 9, unverified remote code:** `curl ... | bash`, `wget ... | sh`, `bash <(curl ...)`, a remote URL run directly, a `git clone`, `git fetch`, or `actions/checkout` of another repository at a branch, tag, or short commit that is then executed, and `gh extension install` without an immutable pin.
   - **Vector 10, install scripts in a privileged job:** `npm ci`, `npm install`, `pnpm install`, `yarn install`, or bare `yarn` without scripts disabled, in a job that also holds a secret or a write permission. Release and publish jobs are the usual place.
4. Check the places a plain YAML read misses: cache or install steps hidden inside composite or reusable actions, whole-workspace cache or artifact paths (`path: .`, `~`, `**`), and attacker text written to `$GITHUB_ENV` on a later line than the assignment.
5. For each 40-character action pin, check that the commit belongs to the action's repository when `gh` is available. If it cannot be checked, record the vector as not checked, never as a pass.
6. Report using [`assets/audit-report-template.md`](assets/audit-report-template.md). Say plainly that this covers the ten critical vectors only and is not a comprehensive audit.
7. Only if the user asks for fixes, apply the smallest same-day fix for each accepted finding, then lint the changed workflows with `actionlint` or `action-validator` when available and confirm the workflow still does its job.

## Guardrails

- **Must not** print, log, or store secret values. Refer to secrets by name only.
- **Must not** install third-party skill packs, scanners, or runners to perform the audit.
- **Must not** report a vector as passing when it could not be checked.
- **Must not** treat SHA pinning alone as proof that an action is safe; the pinned commit must belong to the action's repository.
- **Must not** edit workflows unless the user asked for fixes, and never push or open a pull request unasked.
- **Should** prioritise findings in jobs that publish, release, or hold publish credentials.
- **Should** state platform caveats rather than assume a GitHub default has closed a vector; see [`references/edge-cases.md`](references/edge-cases.md).

## Validation

- Every workflow file, in-repository composite action, and readable reusable workflow was included.
- Each of the ten vectors has a recorded result: pass, finding, or not checked.
- Every finding names the file, line, vector, and the job's secrets or permissions.
- If fixes were made, the changed workflows pass workflow linting and the affected jobs still behave as intended.
## Examples

- "Check whether our npm publish workflow runs dependency install scripts while `NPM_TOKEN` is in scope."
- "Review the `pull_request_target` labeler workflow for pwn-request or cache-poisoning risks."
- "We pipe an installer into bash in CI; audit that and the rest of the workflows against the critical vectors."

More worked examples are in [`references/examples.md`](references/examples.md).

## Reference files

- [`references/ten-vectors.md`](references/ten-vectors.md) - the ten vectors, what to look for, and the smallest fix for each
- [`references/examples.md`](references/examples.md) - unsafe and safer workflow snippets for the vectors most often missed
- [`references/edge-cases.md`](references/edge-cases.md) - platform changes, hidden steps, and checks that need judgement
- [`assets/audit-report-template.md`](assets/audit-report-template.md) - report format for findings, passes, and unchecked vectors
