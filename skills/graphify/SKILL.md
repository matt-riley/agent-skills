---
name: graphify
description: Build and query persistent Graphify knowledge graphs from code, documents,
  papers, images, or video. Use when the user asks to graphify a corpus, needs graph-based
  mapping, path, or community analysis, invokes Graphify commands, or asks a corpus
  question when graphify-out/ already exists.
license: GNU GPL v3
metadata:
  version: 0.2.3 # x-release-please-version
  category: workflow
  audience: general-coding-agent
  maturity: experimental
  kind: reference
---

# /graphify

## Use this skill when

Build, update, query, or export a persistent Graphify graph from code, docs, papers, images, or video. Include path and community analysis, explicit Graphify commands, and questions about an already graphed corpus.

## Do not use this skill when

No graph is needed for routine edits, search, explanation, or architecture work. Use [`code-intelligence`](../code-intelligence/SKILL.md) for navigation and direct analysis for other non-graph questions.

## Inputs to gather

Corpus path(s) or URL, requested operation, and flags such as `--mode deep`, `--update`, or `--cluster-only`.

## First move

Check `graphify-out/graph.json`. For questions about an existing graph, apply the interpreter guard below and run `graphify query "<question>"` immediately. Do not rebuild.

## Workflow

- **Query:** If the CLI is unavailable, use `scripts/query_graph.py` (NetworkX; see `references/query.md`). Answer only from graph output; quote `source_location` for specific facts.
- **Build:** Confirm the user wants a persistent artifact. Follow [`references/default-build-workflow.md`](references/default-build-workflow.md) in order: setup, detection, extraction, construction, clustering, labeling, export, cleanup, and reporting. Load it only for fresh builds, GitHub clones, multi-path merges, or `--help`. Make extraction and export settings explicit for mixed media.
- **Maintenance:** Prefer `--update` for new or changed files. Use `--cluster-only` to recluster without re-extracting. Follow the focused references below.

### Interpreter guard for subcommands

Before `--update`, `--cluster-only`, `query`, `path`, `explain`, or `add`, recover the interpreter if the marker is missing. Run from the project root; this never installs anything:

```bash
bash <skill-dir>/scripts/ensure_python.sh --guard
```

`<skill-dir>` is the directory of this file.

## Guardrails

- Always show the corpus-size warning. Warn before heavy visualization or large rebuilds, especially HTML visualization above 5,000 nodes.
- Mark uncertain edges `AMBIGUOUS`; never invent them. Report token cost and raw numeric cohesion scores, not symbols.

## Validation

Verify Graphify installation at Step 1, nodes before clustering, and outputs on disk after each step. Check requested exports (default: interactive HTML, GraphRAG-ready JSON, and plain-language `GRAPH_REPORT.md`).

## Examples

`/graphify add <url>` fetches into the corpus; `--watch` rebuilds on file changes. Full invocations: `references/default-build-workflow.md`.

## Reference files

- `references/default-build-workflow.md` — Full usage surface and ordered procedure for creating a new graph
- `references/extraction-spec.md` — Subagent prompt template for semantic extraction
- `references/github-and-merge.md` — Clone, cross-repo merge, and monorepo flow
- `references/transcribe.md` — Video and audio transcription
- `references/update.md` — Incremental update and re-cluster flows
- `references/query.md` — `/graphify query`, `/graphify path`, `/graphify explain`, BFS/DFS, `--budget`, NetworkX fallback, `save-result`
- `references/add-watch.md` — Add URL and watch-mode flows
- `references/hooks.md` — Post-commit auto-rebuild hook and native `CLAUDE.md` integration
- `references/exports.md` — Wiki, Neo4j, SVG, GraphML, MCP, and benchmark exports
- `scripts/ensure_python.sh` — Find or install Graphify and record its interpreter
- `scripts/pipeline.py` — Deterministic build, update, transcription, and ingest steps
- `scripts/query_graph.py` — Query, path, and explain without the CLI
- `.graphify_version` — Current graphify version for compatibility checks
