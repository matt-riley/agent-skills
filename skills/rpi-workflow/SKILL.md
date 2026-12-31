---
name: rpi-workflow
description: "Apply a Research → Plan → Implement → Validate workflow for multi-phase work that benefits from explicit phase boundaries. Use when the task is complex, spans many files, or needs durable progress artifacts — not for small fixes, single-file edits, or narrow specialist workflows."
license: GNU GPL v3
metadata:
  version: 1.5.2 # x-release-please-version
  owner: mattriley
  category: governance
  audience: general-coding-agent
  maturity: stable
  kind: task
---

# Research -> Plan -> Implement -> Validate (RPI-V)

## Use this skill when

Multi-phase delivery needs explicit checkpoints, approvals or a durable handoff.

## Do not use this skill when

Use a specialist for narrow tasks, `implementation-review` for plan-only requests, and `git-worktrees` for isolation.

## Inputs to gather

Goal, scope, constraints, success criteria, approval boundaries, existing `plan.md`, relevant `files/` notes and repo checks.

## First move

Read local instructions and inspect the affected paths without editing. Confirm that the work needs multiple phases.

## Workflow

### 1. Research

- Stay read-only; prefer targeted searches and a small set of relevant files over loading broad context.
- Identify the exact files, commands, constraints, and open questions that should shape the plan.
- Save research notes to `files/` only when they help later phases or a future handoff (e.g. `files/research-<topic>.md`).

### 2. Plan

- Use `plan.md` as the primary planning artifact: concrete phases, files to touch, verification commands, success criteria, and notable risks or approvals.
- If the user wants plan approval, stop after updating `plan.md` and route through `implementation-review` before editing code.

### 3. Implement

- Implement one meaningful phase at a time; run planned checks before advancing.
- Keep `plan.md` aligned with reality when scope, sequencing, or risks change.
- Use `files/` for checkpoints or handoffs when context gets crowded or work continues later (e.g. `files/checkpoint-<topic>.md`).

### 4. Validate

- Run the most relevant verification first (targeted), then broaden as needed.
- Compare the result against `plan.md`; call out intentional or accidental deviations.
- Record follow-ups or residual risks; save a handoff note in `files/` only when evidence needs to persist (e.g. `files/validation-<topic>.md`).

## Guardrails

Keep research read-only. Use workspace artifacts, not legacy `/share` or `thoughts/shared/...` paths. Stop for required approvals.

## Validation

On the final revision, run the command that demonstrates each claimed outcome. Inspect the exit status, output, counts, skips and warnings. Report the revision, environment, commands, results, deviations and remaining risks. Separate local checks from hosted checks; mark unavailable evidence unverified. A prior run, a build or a reviewer’s assurance cannot prove an untested behavior.

## Reference files

- Read `references/examples.md` for concrete activation examples and expected behavior.
- Read `references/edge-cases.md` when the task is a near miss, becomes smaller than expected, or
  needs a mid-workflow reset.
- Read `references/prompts.md` when you want phase-by-phase starter prompts that match the native
  workspace-artifact workflow.
