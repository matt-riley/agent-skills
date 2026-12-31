---
name: reverse-prompt
description: "Rewrite a rough request into a repository-grounded execution brief before research, planning, or implementation. Use when the user asks for a sharper prompt, better request, or contract-shaped brief."
license: GNU GPL v3
metadata:
  version: 1.4.0 # x-release-please-version
  owner: mattriley
  category: governance
  audience: general-coding-agent
  maturity: stable
  kind: task
---

# Reverse prompt

## Use this skill when

The user wants a sharper prompt or definition of done, or an underspecified request would materially benefit from a reusable, repo-grounded brief before research, planning, or implementation.

## Do not use this skill when

The request is executable as written, the user wants immediate implementation without a rewrite, or the task is generic prompt advice, always-on instructions, or extension policy.

## Inputs to gather

Extract the objective, scope and exclusions, file/behavior/tool/rollout constraints, deliverable, and approval, review, or completion rules. Ground exact paths, conventions, scripts, tests, and gates in the repo.

## First move

Identify missing structure and choose a mode before deeper work:

- `rewrite-and-return`: prompt help without execution intent. Return the brief and recommend `research`, `plan`, or `implement`; do not start work.
- `rewrite-and-proceed`: both rewrite and action requested. Use the brief internally and continue immediately into the requested phase unless blocked.

## Workflow

1. Follow `references/decision-rules.md` for mode and blockers.
2. Fill `references/brief-template.md` with known paths and checks. When the user wants explicit success criteria or a definition of done, make every condition testable and add failure checks.
3. State assumptions and blockers separately. If a target cannot be inferred safely, constraints materially conflict, or a necessary validation expectation is missing, stop at the rewritten brief plus blocker.
4. Otherwise return or proceed according to mode.

## Guardrails

Preserve intent. Never invent requirements to fill a template. Keep the brief short enough to reuse verbatim.

## Validation

Check the goal, constraints, deliverables, approvals, known files, assumptions, and validation against the request. Confirm the mode matches the decision rules and the next action is obvious.

## Examples

- `Reverse-prompt this request for this repo, then execute it: fix the failing handler tests under @pkg/api.`
- `Improve this prompt only: audit @skills/README.md and tell me the best next prompt to use.`
- `Before you start, sharpen my prompt into a repo-grounded brief and then move into a planning pass: add a new skill under @skills/.`

## Reference files

- `references/decision-rules.md` — mode, blockers, and next phase.
- `references/brief-template.md` — the brief format, with an example.
- `references/context-needs-output.md` — how to list missing files when repository context is the blocker.
