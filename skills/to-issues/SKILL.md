---
name: to-issues
description: "Use when the user wants to turn a plan, spec, PRD, or approved idea into independently grabbable issue-tracker slices, or first needs a PRD synthesized from repository and conversation context for that handoff. Not when repository discovery or a generic handoff artifact is the real need."
license: GNU GPL v3
metadata:
  version: 2.0.1 # x-release-please-version
  category: workflow
  audience: general-coding-agent
  maturity: draft
  kind: task
---

# To Issues

## Use this skill when

Turn a plan, spec, PRD, or approved idea into independently verifiable tracker issues, or synthesize the product requirements first from repo and conversation context.

## Do not use this skill when

- Architecture is too unclear to slice: [`acquire-codebase-knowledge`](../acquire-codebase-knowledge/SKILL.md).
- The deliverable is a reusable markdown handoff: [`workflow-contracts`](../workflow-contracts/SKILL.md).
- It's unclear whether tickets are the next step: [`reverse-prompt`](../reverse-prompt/SKILL.md).

## Inputs to gather

Identify the source artifact, outcomes, user stories, acceptance criteria, scope limits, target tracker, parent or epic, and whether to publish or leave drafts.

## First move

Read the source and conversation. For a supplied issue, fetch its body and comments. Check only repo conventions, ADRs, and linked tickets that affect terminology, boundaries, or dependencies.

## Workflow

1. **Missing product framing only:** follow `references/to-prd.md`, fill `assets/to-prd-prd-template.md` in order, and check `references/to-prd-checklist.md`. Synthesize from known context; ask only scope-changing questions. Skip for an existing PRD, spec, or approved plan.
2. Draft thin tracer-bullet slices using [`references/slicing-guide.md`](references/slicing-guide.md). Each should cross the necessary layers and be demoable or verifiable independently. Prefer several small outcomes over separate database, API, and UI tickets.
3. For each slice, give a title, `AFK` or `HITL` type, blockers or dependency status, covered user stories, concise “What to build” summary, and concrete acceptance criteria. Default to `AFK` unless design, review, or a decision requires a human.
4. Present a numbered breakdown before asking for adjustments. Iterate until the user explicitly approves granularity, dependencies, splits or merges, and classifications.
5. Prepare one ready-to-paste body per approved slice using [`assets/issue-template.md`](assets/issue-template.md). If publication was requested, create blockers first so dependent issues cite real IDs. Otherwise return the complete draft set. If blocked, include the drafts and name the publication blocker.

## Guardrails

- Never publish without both a request and breakdown approval. Never close or modify the parent.
- Use only verified templates, labels, and tracker fields. Check permissions or project setup if publication requires it.
- If scope remains unclear after the PRD step, use `reverse-prompt` rather than guessing.

## Validation

Use [`references/checklist.md`](references/checklist.md) to check complete issue bodies, story coverage, vertical slices, and verified metadata. Reject dependency cycles and confirm publication order respects blockers.

## Examples

- “Draft a PRD from this conversation before we decide how to split the work.”
- “Show me the slices and human review points before opening GitHub issues.”
- “Leave the next wave as ready-to-paste markdown with blockers.”

## Reference files

- [`assets/issue-template.md`](assets/issue-template.md) - starter issue body template for each approved slice.
- [`references/slicing-guide.md`](references/slicing-guide.md) - tracer-bullet slicing rules, `AFK` vs `HITL` guidance, and anti-patterns.
- [`references/checklist.md`](references/checklist.md) - final review checklist for slice quality, dependency order, and publication readiness.
