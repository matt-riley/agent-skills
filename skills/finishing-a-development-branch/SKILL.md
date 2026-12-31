---
name: finishing-a-development-branch
description: "Use when implementation work is complete and you need to decide how to integrate the branch — merging locally, creating a PR, keeping the branch, or discarding the work."
license: GNU GPL v3
metadata:
  version: 3.1.0 # x-release-please-version
  category: workflow
  audience: general-coding-agent
  maturity: stable
  kind: task
---

# finishing-a-development-branch

## Use this skill when

Implementation is complete and the user needs to choose how to integrate it.

## Do not use this skill when

Work is incomplete or blocked. If the user already chose a method, follow that workflow without asking again.

## Inputs to gather

Current branch, base, worktree, test requirements, review and delivery conventions.

## First move

Announce: "I'm using the finishing-a-development-branch skill to complete this work." Confirm the branch and clean worktree. Run applicable tests on the final revision. If missing, failing or skipped, report the blocker; only explicit discard remains available.

## Workflow

After green checks, offer four choices. Execute only the authorized action and target:

1. **Merge locally:** Update the base, merge and rerun checks before approved cleanup.
2. **Push and create PR:** Use `gh pr create` with summary and test evidence. Keep the worktree.
3. **Keep as-is:** Report branch and worktree location; no cleanup.
4. **Discard:** Identify the branch and lost work. Require typed `discard` confirmation before deletion and cleanup.

## Guardrails

Follow `references/decision-rules.md` for option-specific checks and idempotent cleanup. Stop if branch, worktree or authorization changes. Do not infer publication or deletion consent from passing tests.

## Validation

Report the tested revision, command, status and selected action. Verify the resulting base and branch state, PR URL, retained path or confirmed removal as applicable. Distinguish local evidence from hosted checks.

## Examples

- "Tests pass; help me decide whether to merge, PR, keep, or discard this branch."
- "Discard this failed experiment."

## Reference files

- `references/examples.md` — a worked example of each option with commands.
- `references/decision-rules.md` — test gate, commands, cleanup and verification for each option.
- [`git-worktrees`](../git-worktrees/SKILL.md) — worktree lifecycle and `mr_worktree_remove`; prefer its `wt` commands when Worktrunk is installed.
- [`github-cli-pr-workflow`](../github-cli-pr-workflow/SKILL.md) — Option 2 PR + checks handoff.
- [`review-comment-resolution`](../review-comment-resolution/SKILL.md) — post-PR review feedback loops.
