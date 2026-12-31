---
name: autoresearch
description: "Use when running autonomous iterative experiments to optimize a measurable metric on an existing codebase — not for writing tests or diagnosing a specific failure."
license: GNU GPL v3
metadata:
  version: 2.0.1 # x-release-please-version
  category: workflow
  audience: general-coding-agent
  maturity: draft
  kind: task
---

# Autoresearch

## Use this skill when

Optimize a numeric metric through autonomous, measured experiments in a Git repository.

## Do not use this skill when

Skip qualitative goals, test authoring and bug diagnosis. Do not start without approval for a dedicated experiment branch.

## Inputs to gather

Goal, exact benchmark command, extraction rule, `lower_is_better` or `higher_is_better`, allowed and excluded paths, constraints and experiment limit (default unlimited until interrupted).

## First move

Resolve missing measurement details. Confirm the setup below before creating the branch or running experiments.

## Workflow

### Phase 1: Setup confirmation

Summarize all parameters in a table before proceeding:

| Parameter | Value |
| --- | --- |
| Goal | … |
| Metric command | … |
| Metric extraction | … |
| Direction | lower is better / higher is better |
| In-scope files | … |
| Out-of-scope files | … |
| Constraints | … |
| Max experiments | … |
| Simplicity policy | … |

Do not start the loop until confirmed.

### Phase 2: Branch and baseline

1. Create branch: `git checkout -b autoresearch/<tag>`.
2. Read all in-scope files to build full context of the current state.
3. Initialize `results.tsv` in the repo root with the header row (see `references/experiment-guide.md` for the TSV format). Add `results.tsv` and `run.log` to `.git/info/exclude` so they stay untracked without modifying any tracked file.
4. Run the metric command on unmodified code. Record as experiment `0` with status `baseline`.
5. Report baseline to the user before starting the loop.

### Phase 3: Experiment loop

Run until `MAX_EXPERIMENTS` is reached or the user interrupts. Do not stop to ask permission between iterations.

For each experiment:

1. **Think** — analyze previous results and current code. Generate a hypothesis. Consult `references/experiment-guide.md` for strategy ordering (low-hanging fruit first, diversify after plateaus, combine winners, etc.).
2. **Edit** — modify only in-scope files. Keep changes focused and minimal per experiment.
3. **Commit** — `git add <changed files> && git commit -m "experiment: <short description>"`.
4. **Run** — execute the metric command. Redirect to `run.log` (`<command> > run.log 2>&1`).
5. **Measure** — extract the metric from `run.log`. If extraction fails, read the last 50 lines for the error.
6. **Decide**:
   - **Improved**: keep the commit. Update the running best.
   - **Same or worse**: revert with a revert commit — `git revert HEAD --no-edit`. Log status `discard`.
   - **Crash/error**: if a quick single-line fix is obvious, apply it in a new commit and re-run once. If still broken after one fix attempt, revert with `git revert HEAD --no-edit` (or revert both commits if two were made) and log status `crash`. Do not use `--amend` or `reset --hard`.
7. **Log** — append one row to `results.tsv`: `experiment_number  commit_hash  metric_value  status  description`.
8. **Continue** — go to step 1.

### Phase 4: Report

When the loop ends:

1. Print the full `results.tsv` as a formatted table.
2. Summarize: total experiments, kept / discarded / crashed counts, baseline vs. final metric, improvement percentage, top 3 most impactful changes.
3. Show `git log --oneline <start_commit>..HEAD` and identify kept commits using `results.tsv`; the log also includes reverted experiments.
4. Recommend next steps: ideas that were too risky or complex for the automated loop.

## Outputs

- `autoresearch/<tag>` branch whose final tree reflects only kept improvements.
- `results.tsv` (untracked) — full experiment journal.
- `run.log` (untracked) — output from the most recent metric run.
- A written Phase 4 summary report in the chat.

## Guardrails

- Never modify out-of-scope files, even to make a failing metric run succeed.
- Never skip the measurement step. Every experiment must be measured before the keep/discard decision.
- Never use `git reset --hard` as a revert strategy. Always revert with a new commit (`git revert HEAD --no-edit`) to preserve history and avoid data loss.
- Never use `git commit --amend` in the loop. Amended history makes the results log unreliable.
- Never install new dependencies or change environment configuration without explicit user approval.
- Keep changes per experiment small. Large batched changes hide which modification drove the metric.
- Do not keep a change that improves the metric but regresses another metric the user named as a constraint.

## Validation

Check `results.tsv` against the experiment count, accounting for the header and baseline. Remeasure the final retained revision with the baseline command and report the value, constraints and measurement limits. Never report a discarded experiment as the final result.

## Examples

- "Run experiments on `src/compute.ts` to reduce the `npm run benchmark` p95 latency. Keep going until I stop you."
- "I want to minimize `go test -bench=. ./...` ns/op for the `BenchmarkSort` function. File a result log and tell me what you tried."
- "Hill-climb my Rust build time. The metric is `time cargo build --release`, lower is better. Only touch `Cargo.toml` and `src/`."

## Reference files

- `references/experiment-guide.md` — experiment strategy order, TSV format spec, git safety patterns, and constraint handling
- `assets/setup-template.md` — fillable setup table to confirm inputs before the loop starts
