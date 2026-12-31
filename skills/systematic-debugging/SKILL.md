---
name: systematic-debugging
description: "Use when encountering any bug, test failure, unexpected behavior, or persistent error before proposing fixes — especially under time pressure, after multiple failed attempts, or when the root cause is unclear."
license: GNU GPL v3
metadata:
  version: 1.1.1 # x-release-please-version
  category: workflow
  audience: general-coding-agent
  maturity: stable
  kind: task
---

# Systematic Debugging

## Use this skill when

A failure is unexplained, intermittent or persists after attempted fixes.

## Do not use this skill when

The cause is already proven, a specific fix is requested, or only verification remains. Validate the requested change directly.

## Inputs to gather

Exact error output, repro steps, environment, timeline and affected scope.

## First move

Reproduce twice and inspect recent changes (`git log --oneline -10`). If it won’t reproduce, record the environment differences instead of guessing.

## Workflow

1. **Trace:** Follow the failing value across boundaries. Inspect `git diff` and `git show`; compare a working example.
2. **Compare:** Isolate one difference and state a hypothesis with a predicted result that could disprove it.
3. **Test:** Change one variable. Record the outcome. If wrong, undo only your experiment and return to comparison.
4. **Fix:** Once the cause is demonstrated, add a failing regression test and make the smallest root-cause fix.

## Guardrails

Separate observations from assumptions. Never stack speculative fixes. After three failed attempts, stop, challenge the design and escalate with evidence.

## Validation

Rerun the original repro and full relevant suite after the last edit. Report the cause in one sentence, the evidence, change, commands, results and any unverified paths or handoff. A passing unrelated test does not prove the bug fixed.

## Examples

See `references/examples.md` for the three detailed investigation patterns (stack trace, intermittent, post-commit regression) with root cause statements and minimal fixes.

## Reference files

- `references/examples.md` — concrete investigation walkthroughs with symptoms, steps, root causes, and fixes.
- `references/phases-and-rationalisations.md` — full phases, red flags, and common rationalisations table.
- `references/root-cause-tracing.md` — error anatomy, tracing techniques.
- `references/defense-in-depth.md` — logging, observability, layered elimination strategies.
- [`test-driven-development`](../test-driven-development/SKILL.md) — write the failing test in Phase 4.
