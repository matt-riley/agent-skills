---
name: implementation-review
description: "Review completed code changes, diffs, and implementation revisions for merge readiness, or draft and harden an implementation plan before work starts (plan mode). Use for code review, plan review, named reviewer approval, validation gaps, regressions, security risk, or scope drift."
license: GNU GPL v3
metadata:
  version: 1.7.0 # x-release-please-version
  owner: mattriley
  category: governance
  audience: general-coding-agent
  maturity: stable
  kind: task
---

# Implementation review

## Use this skill when

Review a stable diff, branch, PR, commit range or file set, or draft, harden or approve a plan.

## Do not use this skill when

Use `review-comment-resolution` to implement feedback and `rpi-workflow` for a full delivery cycle.

## Plan mode

When the deliverable is a plan rather than finished work, follow `references/plan-review.md`: draft or update the plan first, then review it for repo fit, feasibility, validation, rollout safety, and scope.

- Reviewer-gated, multi-round approval uses [Jason](references/plan-review-personas/jason.md) and [Freddy](references/plan-review-personas/freddy.md) with the verdict tokens in `references/plan-review-review-verdicts.md`, unanimous per round, three rounds at most.
- Reviewer prompts: `references/plan-review-reviewer-prompt.md`. Worked cases: `references/plan-review-examples.md`. Near misses: `references/plan-review-edge-cases.md`.
- A plan is never "approved" by the same agent that wrote it; prefer a different model family, as for code review.

## Inputs to gather

Target revision, project instructions, approved requirements, changed files, validation evidence, requested reviewers and approval rule.

## First move

Freeze the target and share the same diff and evidence with every reviewer. Distinguish advisory review from an explicit approval gate.

## Workflow

1. Use exactly the requested reviewers. When choosing, prefer a different model family from the author. Run separate Standards and Spec reviews, in parallel when available.
2. **Standards:** Cite the repository rule and location. Skip automated lint noise; label smells from `references/reviewer-prompt.md` as judgments, not blockers. Repo rules take precedence.
3. **Spec:** Quote each relevant requirement. Identify missing, incorrect, partial or unrequested behavior. If no spec exists, say so and skip this axis.
4. **Blast radius:** State the assumption that makes the change safe. Trace callers, flags, persisted data, wire formats and other readers. Say whether safety was asserted, located at `file:line`, reasoned through a counterexample or tested against real code. Mark anything short of the last **unproven**.
5. Collect `APPROVE` or `REQUEST_CHANGES`, rationale, required fixes and optional suggestions from each reviewer. Stop on requested changes. After fixes rerun the entire panel against the new revision; only the user may change the panel.

## Outputs

Report separate `## Standards` and `## Spec` sections. Deduplicate within each, never rank across them. Give severity, `path:line`, consequence and verdict impact. Include the safety assumption, evidence and next step.

## Guardrails

Stay read-only unless fixes are explicitly requested. Preserve unrelated work. Prioritize correctness, security, regressions, validation gaps, rollout risk and scope drift. Approval requires every required reviewer on the same revision.

## Validation

- Confirm the reviewed revision, diff, and validation evidence are current.
- State whether the review is advisory, blocked by requested changes, or approved under the requested rule.
- Keep blockers, optional suggestions, residual risks, and follow-up work clearly separated.
- If named reviewers or models are unavailable in the current harness, say so and provide the best available single-review result instead of pretending approvals occurred.

## Reference files

- Read `references/examples.md` when you need concrete trigger examples or a response shape to mirror.
- Read `references/edge-cases.md` when the request is a near miss, partially matches this skill, or the first attempt fails.
- Read `references/reviewer-prompt.md` when preparing or normalizing reviewer prompts for a round.
