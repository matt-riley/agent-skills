---
name: session-store-history
description: "Search and summarize past work from the `session_store` database when the user asks what they worked on before, how a similar problem was handled, or which session, PR, issue, branch, or file changed something."
license: GNU GPL v3
compatibility: Requires a read-only SQL tool and access to the session_store database. Without those, state the limitation and ask for another evidence source.
metadata:
  version: 2.1.0 # x-release-please-version
  owner: mattriley
  category: session
  audience: general-coding-agent
  maturity: stable
  kind: task
---

# Session store history

## Use this skill when

Recover prior activity, decisions, or approaches from past sessions, or trace a session to a file, checkpoint, PR, issue, commit, or branch.

## Do not use this skill when

Use the current turn or repo tools for questions answerable from this checkout. Generic conversation memory, planning, implementation, review, and debugging aren't historical recall.

## Inputs to gather

Extract keywords, synonyms, and explicit filters (repo, branch, ref, path, timeframe). Note whether the user wants recent work, the first occurrence, or the best example, and which IDs, files, or links to return.

## First move

Check for read-only `sql` access to `session_store`. If either is missing, state the limitation and ask for another evidence source. In the first progress update, name the database, evidence sources, and broad-to-narrow plan, for example:

> I'm querying `session_store` turns and checkpoints first, then narrowing by refs and files.

## Workflow

Choose the starting query by question:

- **Recent activity:** order `sessions` and `turns` by timestamp.
- **Worked on X before?** Search with FTS5 `OR` terms and `LIKE` fallbacks. Expand concepts manually with abbreviations, spelling variants, related subsystems, and failure terms.
- **How did we handle X?** Extract the approach from `turns` (requests and answers) and `checkpoints` (durable summaries).
- **Which session changed Y?** Join `sessions` to `session_files` for edits and `session_refs` for PRs, issues, or commits.
- **Which PR or issue?** Start with `session_refs`, then read nearby turns or checkpoints.

Start broad, then narrow candidates using repo, branch, time, path, or ref. Prefer structured joins for named files, branches, and refs. Use `sessions` for repo, branch, summary, and timestamps.

## Guardrails

- Use read-only `session_store`, never scratch `session` or model memory alone. Name the database and tables searched in partial updates.
- Never infer no history from one literal miss. Retry with expanded terms where possible.
- Distinguish similarly named repos and concepts. Flag multiple plausible sessions or no match rather than overstating the evidence.

## Validation

Check each claim against the supporting table and requested scope. Return a short account of what happened, query details, evidence sources, timestamps, session IDs, and relevant refs. Quote short matched snippets when useful.

When maintaining the skill, check the recall boundary against `skills/README.md` and run the matching evals:

- Trigger, anti-trigger, or description changes: `python _shared/run-trigger-evals.py skills/session-store-history/evals/trigger-queries.json`
- Workflow, guardrail, or reference-loading changes: `python _shared/run-functional-evals.py skills/session-store-history/evals/evals.json`

## Examples

- "What did I work on last week in my Go repos?"
- "Have I touched auth token refresh before?"
- "Which session created PR #42?"
- "Did I ever edit `internal/auth/service.go` in a previous session?"

## Reference files

- Read `references/query-patterns.md` when you need table-selection rules, query expansion tactics, or reusable SQL shapes.
- Read `references/request-examples.md` when the user's wording needs to be translated into keywords, filters, and expected evidence surfaces.
