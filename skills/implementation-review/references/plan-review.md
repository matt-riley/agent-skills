# Plan review

Planning stays read-only unless the user asks for implementation. For a contract-shaped brief with no plan artifact, use [`reverse-prompt`](../../reverse-prompt/SKILL.md).

## 1. Gather context

- The goal, scope boundaries, constraints and non-goals.
- Governing docs: `README.md`, `AGENTS.md`, `.github/copilot-instructions.md`, stack manifests and task-specific instructions.
- The current plan, research, issue or ticket, plus rejected approaches and reviewer comments that must carry forward.
- The review rule: advisory, named reviewers or unanimous approval.

## 2. Draft or update the plan

Do this before asking anyone to approve it. Revise the existing plan artifact, not a chat summary. For a new plan, prefer a workspace `plan.md` unless the user wants it in the repo. Resolve ambiguous requirements before calling the plan executable.

The plan must contain:

- problem statement and approach grounded in the repo's actual structure and tooling
- phased tasks with success criteria and exact validation commands
- scope boundaries and non-goals
- risks: migrations, rollout hazards, coordination with other repos or teams
- open assumptions or blockers, and the next implementation step

## 3. Review

- **No gate requested:** pressure-test feasibility, testing, rollout and scope yourself. Don't invent approval rules or a reviewer loop.
- **Reviewers named:** use exactly that set.
- **Reviewer-gated or multi-round approval, no names given:** use [Jason](plan-review-personas/jason.md) and [Freddy](plan-review-personas/freddy.md).

For gated rounds, follow the [prompt and verdict contract](plan-review-review-verdicts.md). If any reviewer requests changes, update the plan and rerun the full set on the new revision. Only the user may change the panel.

If named reviewers or models are unavailable, say so. Never fabricate approval.

## 4. Finish

Report the latest plan revision, the status (approved, blocked for revision or advisory-only), each reviewer's verdict by round, required changes separate from optional suggestions, open assumptions and the next step. Stop there unless the user asks to implement or an approved workflow continues.
