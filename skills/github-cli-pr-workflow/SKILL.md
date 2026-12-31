---
name: github-cli-pr-workflow
description: "Use when a branch needs GitHub CLI PR lifecycle work, like creating or updating a PR, watching checks for a pushed head SHA, or preparing PR handoff before review."
license: GNU GPL v3
metadata:
  version: 3.0.0 # x-release-please-version
  category: workflow
  audience: general-coding-agent
  maturity: draft
  kind: task
---

# GitHub CLI PR workflow

## Use this skill when

Create or update a PR with `gh`, watch checks or workflow runs for a pushed branch, or hand off status before review.

## Do not use this skill when

- Failed checks need diagnosis: [`github-actions-failure-triage`](../github-actions-failure-triage/SKILL.md).
- Review comments need decisions or follow-up commits: [`review-comment-resolution`](../review-comment-resolution/SKILL.md).
- Choosing merge, PR, keep or discard: [`finishing-a-development-branch`](../finishing-a-development-branch/SKILL.md).
- Setting up an isolated lane: [`git-worktrees`](../git-worktrees/SKILL.md).

## Inputs to gather

Requested action, target base, existing PR number (if any), required checks and review timing. For metadata, check title/body conventions, linked issues and release-note requirements.

## First move

Confirm the current branch and head SHA are pushed to the expected remote. **Only report checks for the current pushed head SHA.**

## Workflow

1. For a new PR, use `gh pr create` with the intended base and summary. For updates, change only requested fields (title, body or base). For status only, skip edits.
2. Watch with `gh pr checks --watch` or list runs scoped to the pushed SHA.

## Outputs

Give PR number and URL, exact SHA, check status (pass, fail, blocked or running), blockers and the next workflow when handing off.

## Guardrails

Never infer green from earlier commits, missing required checks or pending runs. Hand off diagnosis and review adjudication separately.

## Validation

Recheck PR base, head branch and SHA against the reported runs. If the head moved, reassess the new SHA.

## Examples

- "Create a PR from this branch and watch required checks."
- "Update PR #412's title and body, then report checks for its latest commit."

## Reference files

- [`references/pr-lifecycle-commands.md`](references/pr-lifecycle-commands.md) - focused `gh` command sequence for create, update, and check-watch flows.
- [`references/routing-scenarios.md`](references/routing-scenarios.md) - route-to and route-away scenarios to avoid overlap with adjacent skills.
