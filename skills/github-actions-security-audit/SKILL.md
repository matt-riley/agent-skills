---
name: github-actions-security-audit
description: "Audit GitHub Actions workflows against ten critical CI attack vectors, such as template injection, pwn requests, cache poisoning, impostor action SHAs, secrets dumps, GITHUB_ENV hijacks, write tokens on untrusted triggers, credentials in caches or artifacts, unverified remote fetches, and dependency install scripts in secret-bearing release jobs. Use for a CI security audit or hardening review, not for diagnosing a failing run."
license: GNU GPL v3
metadata:
  version: 1.2.0 # x-release-please-version
  category: ci
  audience: general-coding-agent
  maturity: draft
  kind: task
---

# GitHub Actions security audit

Use this skill when the task is to check a repository's GitHub Actions workflows for the ten critical attack vectors: complete paths from someone with no repository access to stolen secrets, a write token, or a poisoned release. It is a read-first audit. Report findings with evidence; change workflows only when the user asks for fixes.

The checklist borrows the ten-vector selection from StarSling's MIT-licensed `ci-secure` skill ([starslingdev/skills](https://github.com/starslingdev/skills)). It is rewritten here as a manual checklist. Do not install StarSling's skill pack, its scanner, or any third-party runner as part of this audit.

## Use this skill when

- The user asks whether CI is secure, or wants a GitHub Actions security audit, hardening review, or workflow security check.
- A release, publish, or deploy workflow holds secrets or write permissions and needs checking before it is trusted.
- A workflow uses `pull_request_target`, `workflow_run`, `issue_comment`, or another trigger that people outside the team can start.
- A review of new or changed workflow files should confirm they do not open one of the ten vectors.

## Do not use this skill when

- A workflow run, job, or check is failing and the goal is to find out why. Use [`github-actions-failure-triage`](../github-actions-failure-triage/SKILL.md).
- The goal is to reproduce a failure locally with `act`. Use [`github-actions-local-repro`](../github-actions-local-repro/SKILL.md).
- The goal is CI speed, cost, or runner choice.
- The task is general application security, such as auth or request handling. Use [`security-basics`](../security-basics/SKILL.md).
- The task is triaging leaked secrets found by a scanner. Use [`secret-scan-triage`](../secret-scan-triage/SKILL.md).

## Routing boundary

| Situation | Use this skill? | Route instead |
| --- | --- | --- |
| Audit workflows for CI attack vectors or hardening gaps | Yes | - |
| A run, job, or check is failing | No | [`github-actions-failure-triage`](../github-actions-failure-triage/SKILL.md) |
| Reproduce a failing job locally with `act` | No | [`github-actions-local-repro`](../github-actions-local-repro/SKILL.md) |
| Auth, logging, or sensitive-endpoint guardrails in application code | No | [`security-basics`](../security-basics/SKILL.md) |
| Gitleaks findings or leaked credentials in the repository | No | [`secret-scan-triage`](../secret-scan-triage/SKILL.md) |
| Integrity manifests for agent plugins and tools | No | [`agent-supply-chain`](../agent-supply-chain/SKILL.md) |

## Inputs to gather

- Every workflow under `.github/workflows/`, plus composite actions in the repository and any reusable workflows the repository calls, including those in another repository when they can be read.
- Which jobs hold secrets other than `GITHUB_TOKEN`, which jobs have write permissions, and which jobs publish or release.
- The trigger of each workflow, and whether people outside the team can start it.
- Whether the repository accepts fork pull requests, and whether it runs on GitHub Enterprise Server or a third-party cache backend.

## First move

List the workflow files and mark every job that holds a secret or a write permission. Those jobs are where a finding matters most, so audit them first, then the rest.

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
- Smoke test:
  - should trigger: "Audit our GitHub Actions workflows for CI security issues, especially the release job."
  - should not trigger: "The release workflow started failing after a permissions change; find out why." (→ `github-actions-failure-triage`)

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
