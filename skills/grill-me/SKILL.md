---
name: grill-me
description: "Use when the user wants to be interviewed or stress-tested about a plan, design, or decision, including explicit requests to 'grill me'. If they also mention CONTEXT.md, ADRs, or a domain glossary, use the documentation mode; otherwise keep the session pure interrogation and do not create docs."
license: GNU GPL v3
metadata:
  version: 2.1.0 # x-release-please-version
  category: workflow
  audience: general-coding-agent
  maturity: draft
  kind: task
---

# Grill me

## Use this skill when

The user wants an interview (“grill me”) to stress-test a plan, design, or decision before committing.

## Do not use this skill when

- Too vague to interrogate → [`reverse-prompt`](../reverse-prompt/SKILL.md).
- Completed plan needs reviewer-gated rounds (e.g. Jason/Freddy) → [`implementation-review`](../implementation-review/SKILL.md).
- Standalone README, guide, or runbook → [`writing-and-editing`](../writing-and-editing/SKILL.md).

## Inputs to gather

The plan or decision, prior discussion, and available code to verify claims.

## First move

Default to interrogation only. If the user explicitly signals documentation intent by mentioning `CONTEXT.md`, ADRs, or a domain glossary, check for `CONTEXT.md`, `CONTEXT-MAP.md`, and `docs/adr/`. Otherwise neither look for nor change these artifacts.

## Workflow

1. Start with the first unresolved decision. Inspect the code instead of asking the user what it can answer.
2. Ask **one question at a time**, with a recommended answer, via the available user-input mechanism. Resolve dependencies before moving down each branch.
3. In documentation mode, challenge fuzzy terms against the glossary and code. Create or update `CONTEXT.md` inline as terms are resolved.
4. Continue until every branch is resolved and the user confirms shared understanding.

## Guardrails

In documentation mode, use the reference formats. Define only project-specific domain terms, one sentence each. Offer ADRs only for surprising, hard-to-reverse trade-offs.

## Validation

Finish with a short recap of the decisions. Confirm that no branch is unresolved unless the user deferred it, and that files changed only in documentation mode.

## Examples

- “Grill me on my notification refactor.” → questions only.
- “Grill me on cancellations and build CONTEXT.md as we go.” → documentation mode.
- “Sharpen this vague request before I start.” → `reverse-prompt`.

## Reference files

- `references/session-playbook.md` — question order, scenarios, contradictions, and fuzzy terms.
- `references/context-format.md` — `CONTEXT.md` and `CONTEXT-MAP.md` formats, for documentation mode only.
- `references/adr-format.md` — when to offer an ADR and its format, for documentation mode only.
