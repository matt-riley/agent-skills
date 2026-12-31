---
name: workflow-contracts
description: "Use when a task needs a durable handoff artifact for planning, review, or execution in agent-driven workflows — not just a chat summary."
license: GNU GPL v3
metadata:
  version: 2.0.1 # x-release-please-version
  category: workflow
  audience: general-coding-agent
  maturity: draft
  kind: task
---

# Workflow contracts

## Use this skill when

Create or consume a durable `v1` planner handoff, review decision, or implementation record that another phase can use without chat history.

## Do not use this skill when

- A chat summary suffices, or the task is a new workflow, client-specific parser, hook, or enforcement layer.
- Use [`skill-creator`](../skill-creator/SKILL.md) for skill packages or new artifact formats, global or scoped instructions for standing policy, and [`to-issues`](../to-issues/SKILL.md) for requirements or ticket breakdowns.

## Inputs to gather

Identify the phase, destination, goal or `task_id`, files in scope, constraints, evidence, and verification commands. Collect prior notes, legacy artifacts, and reviewer roles where relevant.

## First move

Select the `assets/` template by what the next phase needs:

- **Planner handoff:** scope, acceptance criteria, and commands for the executor.
- **Review outcome:** explicit `approve`, `revise`, or `blocked` decision with evidence.
- **Execution record:** changes, validation results, blockers, and next action.

## Workflow

1. Map any legacy prose needed downstream into `v1` markdown. Use `v1` for new and revised artifacts.
2. Set `contract_type`, `contract_version: v1`, `created_by`, `status`, and phase-specific fields per [`references/contract-spec.md`](references/contract-spec.md).
3. Fill the required sections with concrete commands, evidence, or decisions. Save the short, phase-specific artifact at the intended destination and hand it off with an explicit next action.

## Guardrails

- Preserve template keys and headings unless revising the spec itself. Don't invent another migration format or build parsers or orchestration here.
- Never imply approval or invent missing evidence. Use `blocked` or, where supported, `draft` and state what's missing.

## Validation

- Apply [`references/checklist.md`](references/checklist.md): verify template, version, required fields, valid status, and populated headings. Can the next agent act on the commands, evidence, and blockers without reconstructing the conversation?
- Use realistic values, not ellipses, in examples. Run [`scripts/validate-contracts.mjs`](scripts/validate-contracts.mjs) after changes to `assets/`, `references/`, or contract samples.

## Examples

- Convert an approved plan to a `status: ready` handoff with `task_id` and validation commands.
- Record `status: revise` with accepted and unresolved review comments.
- Record changed files, checks run, and the remaining implementation blocker.

## Reference files

- [`references/contract-spec.md`](references/contract-spec.md) - required frontmatter keys and headings for each `v1` contract
- [`references/terminology.md`](references/terminology.md) - shared terms used across planning, review, and execution
- [`references/rollout-and-compatibility.md`](references/rollout-and-compatibility.md) - migration rules, cutover conditions, and legacy-artifact handling
- [`references/checklist.md`](references/checklist.md) - final artifact validation checklist
- [`references/examples.md`](references/examples.md) - filled planner, review, and execution examples with concrete values
- [`assets/planner-handoff-v1.md`](assets/planner-handoff-v1.md) - template for planner-to-executor handoffs
- [`assets/review-outcome-v1.md`](assets/review-outcome-v1.md) - template for machine-decidable reviewer responses
- [`assets/execution-record-v1.md`](assets/execution-record-v1.md) - template for implementation and verification handoffs
- [`scripts/validate-contracts.mjs`](scripts/validate-contracts.mjs) - local validator for `v1` contract artifacts
