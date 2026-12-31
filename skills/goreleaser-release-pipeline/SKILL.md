---
name: goreleaser-release-pipeline
description: "Use when setting up, debugging, or fixing a GoReleaser v2 release pipeline — especially Release Please tag issues, missing release assets, or publish jobs that fail after a release is created, not when the main task is generic CI triage or PR handling."
license: GNU GPL v3
metadata:
  version: 1.0.2 # x-release-please-version
  category: ci
  audience: general-coding-agent
  maturity: draft
  kind: task
---

# GoReleaser release pipeline

## Use this skill when

Wire Release Please to GoReleaser v2 or fix invalid tags, skipped or failing publish jobs, missing GitHub release assets or release-number continuity.

## Do not use this skill when

- Neither tool is in scope. For generic runner, cache, permission or environment failures, use [`github-actions-failure-triage`](../github-actions-failure-triage/SKILL.md).
- Branch integration or cleanup needs [`finishing-a-development-branch`](../finishing-a-development-branch/SKILL.md); PR creation, updates and checks need [`github-cli-pr-workflow`](../github-cli-pr-workflow/SKILL.md).

## Inputs to gather

Run URL and failed step, actual tag and release assets, expected numbering and downstream consumers, Release Please outputs (`release_created`, `tag_name`) and repo validation commands.

## First move

Read the active release workflow (including reusable publish jobs), Release Please config and `.goreleaser.yaml` together. For an empty release, verify the publish job ran before changing GoReleaser config.

## Workflow

1. **Invalid tag:** For single-package repos set `include-component-in-tag: false` so Release Please emits `vX.Y.Z`, not `gh-depdash-v1.1.1`.
2. **Skipped publish:** Inspect the token, trigger, `needs:` and `if:`. GitHub can suppress follow-on events created with `GITHUB_TOKEN`. With that token, chain publishing in the same workflow, not a separate `release: published` workflow.
3. **Release handoff:** Gate on `${{ steps.release.outputs.release_created }}` and build the exact `${{ steps.release.outputs.tag_name }}`. Pass these as job outputs across jobs. Check artifact handoff and tag availability if publishing fails.
4. **Missing history:** Use `fetch-depth: 0` in `actions/checkout` for GoReleaser changelogs. Shallow clones can silently omit entries.

## Outputs

Explain the failure and show the corrected tag, publish gate and release-to-asset path with validation evidence.

## Guardrails

- If a downstream workflow must trigger from a Release Please tag, prefer a dedicated PAT over `GITHUB_TOKEN`.
- Preserve defined releases and numbering, especially for Datadog or other correlation. Simplify around main-based tags and immutable artifact promotion, not by dropping or renumbering releases.
- Hand off generic Actions failures rather than redesigning CI.

## Validation

Run `goreleaser check` after config edits and before committing. Run repo workflow validation for workflow changes. Trace a `vX.Y.Z` release through the actual outputs and conditions to confirm the publish job would run for the previously empty release path.

## Examples

- "Release Please created `v1.4.0` without binaries. Why didn't publishing run?"
- "Fix GoReleaser's rejection of `gh-depdash-v1.1.1` without renumbering releases."

## Reference files

- [`references/release-please-goreleaser-config.md`](references/release-please-goreleaser-config.md) — annotated workflow, tag settings, output gate, checkout depth and config check.
