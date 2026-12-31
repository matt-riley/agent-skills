---
name: code-intelligence
description: "Use when navigating or refactoring code — choosing between LSP, rg, or semantic search tools; an LSP call returns empty and you need to know if it failed; or a tool substitution needs disclosure."
license: GNU GPL v3
metadata:
  version: 1.1.1 # x-release-please-version
  category: workflow
  audience: general-coding-agent
  maturity: draft
  kind: reference
---

# Code Intelligence

## Use this skill when

Choose a navigation or refactoring tool, interpret empty LSP results or verify and disclose a substitution. This is language-agnostic guidance, not enforcement.

## Do not use this skill when

Use `rg` directly for literals, `glob`/`find` for trees, `ast-grep` for structural search and codemods, and `context-map` for pre-edit file and test maps. Defer ecosystem setup and capability matrices (e.g. `terraform-ls`) to domain skills.

## Inputs to gather

Identify the symbol or concept, target file, workspace and language.

## First move

Choose by goal using the [precedence table](references/tool-precedence.md#precedence-table):

- **Symbol relationships and rename safety:** check for a running language server and indexed workspace; prefer LSP.
- **Exact text, exhaustive enumeration, config or values:** `rg` then read matches. Text search includes comments and strings and cannot establish symbol scope.
- **Fuzzy concepts or cross-repo discovery:** use host-provided semantic search when available, including after LSP or grep misses. Never use it for counts or completeness claims.

## Workflow

1. [Anchor the LSP call](references/lsp-calls.md#position-anchoring) with a text search for `file:line:character`. A bare symbol is a usage error, not evidence of server failure.
2. Use `goToDefinition`, `findReferences`, hover, diagnostics or call hierarchy as needed. Read returned locations for source text; positions alone aren't evidence of what the code does.
3. Before mass edits, confirm references via LSP. Prefer `prepareRename`/`rename` and rerun diagnostics afterward.
4. Redirect unsupported operations to an appropriate alternative, not a finding. For empty results apply the gate below.

## Degradation Gate

- **No tool, unsupported file type or server won't start:** disclose and use scoped `rg`/glob directly.
- **Callable LSP returns empty:** allow text fallback only after [all three checks](references/degradation-and-disclosure.md#degradation-gate):
  1. `documentSymbol` returns symbols for an in-scope file.
  2. The failed call used a verified position, not a name alone.
  3. One cold-start retry at that position still returns empty.

## Guardrails

- Before claiming a tool is absent, shimmed or aliased, [prove it](references/degradation-and-disclosure.md#anti-phantom-shim-proof): `type -a <tool>`, `ls -l <resolved-path>`, `<tool> --version`.
- Never invent definitions or call relationships. Only claim a symbol is unused if the language server confirms no references.
- Disclose **any substitution or omission on the first response line**:

```
Intended: <tool>. Actual: <tool>. Reason: <why>. Impact: <completeness/confidence>.
```

## Validation

Name the tool supporting each claim. Caller searches and safe renames require symbol evidence; literal line counts such as `rg 'TODO' | wc -l` don't.

## Examples

- Find TypeScript callers: `rg -n 'validateToken'`, locate `src/auth.ts:42:10`, run LSP `incomingCalls` there and read each caller.
- After the gate passes: `Intended: findReferences (LSP). Actual: rg. Reason: anchored call still empty after retry on responsive server. Impact: text matches may include comments and strings.`

## Reference files

- [`PROVENANCE.md`](PROVENANCE.md) — authorship and history
- [Tool precedence](references/tool-precedence.md) — task matrix and semantic search limits
- [LSP calls](references/lsp-calls.md) — anchoring, unsupported operations and offset drift
- [Degradation and disclosure](references/degradation-and-disclosure.md) — gate, disclosure and tool verification
