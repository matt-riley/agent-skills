---
name: agentic-eval
description: "Use when designing or implementing an evaluation loop for AI agent outputs — reflection loops, evaluator-optimizer pipelines, LLM-as-judge scoring, or rubric-based iteration. Not when running an existing test suite or reviewing a completed artifact without iterating."
license: GNU GPL v3
metadata:
  version: 2.0.1 # x-release-please-version
  category: workflow
  audience: general-coding-agent
  maturity: draft
  kind: task
---

# Agentic Evaluation

## Use this skill when

Build a reflection, evaluator-optimizer or judge loop that scores and refines agent outputs.

## Do not use this skill when

Run existing checks directly for verification. Use `systematic-debugging` for a specific bug, `test-driven-development` for test-first work and `implementation-review` for one-off code review.

## Inputs to gather

Target behavior, representative fixtures, rubric, success threshold and iteration budget.

## First move

Freeze criteria before generation. Prefer objective outcomes when available; reserve a judge for criteria that need judgment.

## Workflow

1. Name the application behavior under evaluation and the success criteria.
2. Choose a strategy from [`references/patterns.md`](references/patterns.md): outcome-based, LLM-as-judge, or rubric-based.
3. Complete the setup checklist in [`assets/eval-checklist.md`](assets/eval-checklist.md) (criteria, threshold, max iterations, logging).
4. Isolate generate → evaluate → optimize steps; keep the evaluator replaceable.
5. Run the loop with a hard `max_iterations` bound and a convergence check.
6. Log full trajectories (input, output, score, critique) for every iteration.
7. Stop on threshold met, no improvement, or budget exhaustion; report structured scores.
8. Feed failures back into evaluator criteria, prompts, or optimization steps, then re-run.

## Guardrails

Set `max_iterations` before starting (typically 3–5). Require structured JSON scores and critique; treat malformed output as failure, never approval. Redact sensitive data from logs. Change criteria between runs, not mid-loop.

## Validation

Exercise threshold success, stalled scores, malformed judge output and budget exhaustion. Verify the stop reason and per-iteration trajectory for each.

## Examples

- "Add a self-critique loop to my report-generation agent that retries up to three times if the rubric score is below 0.8."
- "Implement an evaluator-optimizer where a separate LLM judge scores code clarity and the generator rewrites until it passes."
- "Build a rubric-based evaluator with accuracy, completeness, and style dimensions that returns a weighted score as JSON."

## Reference files

- `references/patterns.md` — The three evaluation strategy patterns (outcome-based, LLM-as-judge, rubric-based) with annotated Python examples and a best-practices table.
- `assets/eval-checklist.md` — Implementation checklist: setup, loop wiring, convergence, logging, and safety items to confirm before shipping.
