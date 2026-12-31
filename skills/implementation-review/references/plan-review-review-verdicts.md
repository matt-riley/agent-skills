# Plan review contract

## Reviewer prompt

Send every reviewer the same plan revision and this prompt, plus their persona file if they have one:

```text
Review the current implementation plan for correctness, repo fit, validation coverage, rollout safety, and scope discipline.

Return exactly:
1. Verdict: exactly one token, written exactly as shown: [PLAN-APPROVED] or [PLAN-REVISE-NEEDED]
2. Required changes, specific and actionable
3. Optional suggestions
4. Approval rationale

Focus on materially important gaps only. Do not nitpick style. Do not edit files.

Context:
- Repo: <repo>
- User goal: <goal>
- Constraints: <constraints>
- Plan revision: <revision or path>
- Approval rule: all required reviewers participate in every round; the plan is not final until every required reviewer approves
```

## Verdicts

- Only `[PLAN-APPROVED]` and `[PLAN-REVISE-NEEDED]` count. They are case-sensitive and may appear anywhere in the response.
- A response with no token, both tokens or a variant such as `[Approved]` counts as not approved.
- The plan is approved only when every configured reviewer returns `[PLAN-APPROVED]` in the same round. A single configured reviewer is enough if that is the whole panel.

## Rounds

1. All reviewers assess the same revision independently, in parallel or in sequence.
2. On any rejection, merge duplicate findings, keep materially different concerns separate, put blockers before polish and update the plan.
3. Rerun the full panel on the new revision. Reviewers judge its current merits, not whether every earlier suggestion was adopted.

Stop after **three complete rounds**. Without unanimity, report "not approved (max rounds reached)". Only the user can then accept the plan, keep revising or authorise more rounds.

## Personas

Each reviewer persona is `plan-review-personas/<id>.md`: YAML frontmatter with `id` (matching the filename), `name`, `role`, `focus` and `tone`, then a rubric and approval criteria.

- When the user names no panel, every persona file in the directory reviews each round and must approve. If there are none, stop and say so.
- The user can add, rename or remove files to change the panel. A persona added mid-review joins from the next round.
- Keep model names out of persona files; assign models at runtime.
