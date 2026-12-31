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

Audit or harden GitHub Actions workflows against ten CI attack vectors.

## Do not use this skill when

Use [`github-actions-failure-triage`](../github-actions-failure-triage/SKILL.md) for failing runs or local `act` reproduction, [`security-basics`](../security-basics/SKILL.md) for application controls and [`secret-scan-triage`](../secret-scan-triage/SKILL.md) for scanner alerts. Exclude speed, cost and runner selection.

## Inputs to gather

Inventory `.github/workflows/`, local composite actions and readable external reusable workflows. Record triggers, fork access, token permissions, secrets beyond `GITHUB_TOKEN`, publish jobs, Enterprise Server and third-party caches.

## First move

Run the bundled scanner on the repository root. The path is relative to this skill's directory, so resolve it from there:

```bash
python3 scripts/scan_workflows.py <repo-root> --verify-pins
```

It lists the inventory (triggers, effective permissions, secret names) and candidates by vector with file and line. `--verify-pins` makes read-only `gh api` calls; omit it when `gh` is unavailable. Add `--json` for structured output.

**Scanner output is a list of candidates, not an audit.** It cannot follow scripts, external actions, values passed between steps or repository settings. "No candidates" is not a pass.

## Workflow

1. Confirm or dismiss each candidate by reading the job around it. Start with secret-bearing, write-enabled and release jobs.
2. Walk all ten vectors in [`references/ten-vectors.md`](references/ten-vectors.md) against every workflow, including those with no candidates. Record pass, finding or not checked, with file and line. If Python is unavailable, do the whole walk by hand.
3. Read what the scanner cannot: everything under "Incomplete", scripts and Make targets called from `run:`, installs and cache writes inside actions, and the places in [`references/edge-cases.md`](references/edge-cases.md).
4. For vector 4, only `on-default-branch` shows that the action's repository owns the commit. Match `off-default-branch` pins to a release tag. Record `unverified` pins as not checked, never as a pass.
5. Report using [`assets/audit-report-template.md`](assets/audit-report-template.md). Say plainly that this covers the ten critical vectors only and is not a comprehensive audit. List the scanner's "Hardening" items separately.
6. Only if the user asks for fixes, apply the smallest same-day fix for each accepted finding, then lint the changed workflows with `actionlint` or `action-validator` when available and confirm the workflow still does its job.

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

## Reference files

- [`scripts/scan_workflows.py`](scripts/scan_workflows.py) - static candidate scan and pin lookup; `--help` lists what it cannot detect
- [`references/ten-vectors.md`](references/ten-vectors.md) - the ten vectors, what to look for, and the smallest fix for each
- [`references/examples.md`](references/examples.md) - unsafe and safer workflow snippets for the vectors most often missed
- [`references/edge-cases.md`](references/edge-cases.md) - platform changes, hidden steps, and checks that need judgement
- [`assets/audit-report-template.md`](assets/audit-report-template.md) - report format for findings, passes, and unchecked vectors
