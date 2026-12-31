---
name: resolve-open-loops
description: "Use when the stabilisation-guard blocks the session because of active open_loop or assistant_goal memories, or when the user explicitly asks to review and close out pending items in Lore."
license: GNU GPL v3
compatibility: Requires Lore memory tools (memory_search, memory_forget, memory_status) and the stabilisation-guard open-loop flow. Without Lore, surface unavailability and stop.
metadata:
  version: 2.0.1 # x-release-please-version
  category: workflow
  audience: general-coding-agent
  maturity: draft
  kind: task
---

# Resolve Open Loops

## Use this skill when

The stabilisation-guard fires at `onSessionStart` or blocks a tool call with `/resolve-open-loops`, or the user requests a Lore backlog review or pre-session cleanup for this repo.

## Do not use this skill when

Use `memory_search` for general questions, `lore_recall` for recent sessions, and `lore_onboard` for new repo history. Skip triage when unblocked and asked to implement immediately.

## Inputs to gather

Confirm Lore availability (`memory_status` if unsure) and current repo (`memory_search` scopes automatically). Note the guard's count and any user-reported completions.

## First move

Run both searches in parallel before asking anything:

```
memory_search  query="open loops and pending goals"  type="open_loop"     limit=50
memory_search  query="open loops and pending goals"  type="assistant_goal" limit=50
```

If both return zero, report that the guard should not fire next session and stop.

## Workflow

1. Present a combined numbered list grouped by type, showing **id**, **first 120 characters**, and **scope** (`repo`, `global`, or `transferable`).
2. Ask the user for each disposition, individually or in small thematic groups. Act only on confirmed items or reviewed, confirmed batches.

| Outcome | Action |
| --- | --- |
| **Done** — the work was completed | `memory_forget id=<id> supersededBy="resolved: <brief outcome>"` |
| **Superseded** — a newer item replaces it | `memory_forget id=<id> supersededBy="<newer-id or description>"` |
| **Still open** — genuinely unfinished | Leave it; acknowledge it in context so the user can decide to tackle it now |
| **Invalid** — stale or wrong scope | `memory_forget id=<id> supersededBy="stale: removed during triage"` |

3. Repeat both searches. At zero, report that the guard will stand down next session. Otherwise report the remaining count, explain the guard will still warn, and let the user decide whether to continue.
4. For a resolved commitment or recurring pattern, offer to save the lesson. Only with user agreement:

```
memory_save  content="<what was learned>"  type="commitment"  scope="repo"
```

## Guardrails

- If Lore is unavailable, uninitialised, or locked, surface the error and stop. Never access the DB directly.
- Never forget a `global` item without explicit confirmation; it affects every repo. Treat `transferable` items as read-only and resolve them in their originating repo.
- Keep `supersededBy` human-readable: prefer `resolved: deployed to prod` over a bare UUID.

## Validation

Account for each reviewed item with an evidence-backed status and clear resolution. Include next owner and context for handoffs or deferrals.

## Examples

- “The guard fired with 12 items. Clear the ones that are done.” → review before forgetting.
- “Search Lore for what we know about auth.” → `memory_search` directly.

## Reference files

- [`references/memory-types.md`](references/memory-types.md) — memory type definitions, `memory_search` output format, `memory_forget` call shapes, and recommended `supersededBy` phrases for each resolution outcome
