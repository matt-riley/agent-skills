---
name: example-skill
description: "Use when <specific request or situation>. Not when <adjacent skill> is more appropriate."
license: GNU GPL v3
metadata:
  version: 1.0.0 # x-release-please-version
  category: workflow
  audience: general-coding-agent
  maturity: draft
  kind: task
---

# Example skill

## Use this skill when

- The user asks to `<primary task>`.
- The request needs `<workflow, guardrail, or local knowledge>`.

## Do not use this skill when

- The main need is `<near miss>`: use `<other skill>`.

## Inputs to gather

`<Facts that change the approach>`

## First move

`<First concrete action>`

## Workflow

1. `<Step or decision>`

## Guardrails

- `<Constraint that prevents a likely or costly mistake>`

## Validation

- `<Command or evidence that proves success>`

## Examples

- “`<Realistic user request>`”

## Reference files

- Read `references/failure-modes.md` when `<condition>`. Rename it for its content, or delete it if the skill does not need one.
