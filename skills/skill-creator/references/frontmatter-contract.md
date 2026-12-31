# Frontmatter contract

The validators reject unknown top-level keys, a wrong licence, non-string metadata, and upstream provenance keys. This file explains which values to choose.

```yaml
---
name: my-skill
description: "Use when <trigger>. Not when <adjacent skill> is more appropriate."
license: GNU GPL v3
metadata:
  version: 1.0.0 # x-release-please-version
  category: workflow
  audience: general-coding-agent
  maturity: draft
  kind: task
---
```

| Field | Choice |
| --- | --- |
| `license` | Always `GNU GPL v3`; the text is the repository-root `LICENSE` |
| `compatibility` | Only when a tool or environment assumption affects use |
| `metadata.version` | Release-managed skills. Release Please updates it from the manifest; do not bump it by hand |
| `metadata.category` | A family label already used in the catalog |
| `metadata.audience` | `general-coding-agent` unless narrowly specialised |
| `metadata.maturity` | `draft` while shaping; `stable` once proven, with paired evals; `experimental` if likely to change quickly. `beta` is legacy |
| `metadata.kind` | `task` for a workflow with inputs, steps, and validation; `reference` for lookup, where navigation replaces the workflow sections |

Set all four of `category`, `audience`, `maturity`, and `kind` on active skills. Document any new `metadata` field here before using it. If it affects only one skill, put it in that skill's body or a reference.

Put attribution in the commit message or `PROVENANCE.md`. Put argument hints in `## Inputs to gather`.

## `agents/openai.yaml`

Set `interface.display_name`, `interface.short_description` (a copy of `description`), and `policy.allow_implicit_invocation`. Use `true` by default. Use `false` for meta, routing, lifecycle-wrapper, or personal-harness skills that would crowd out sharper skills on generic prompts, such as `code-intelligence`, `rpi-workflow`, and `session-store-history`.
