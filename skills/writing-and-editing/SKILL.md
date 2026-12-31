---
name: writing-and-editing
description: "Draft, co-author, and edit documents, audit prose readability, and review short audience-facing metadata strings. Use when the primary task is writing quality: a new or restructured doc, iterative co-authoring with reader feedback, a readability pass, or copy review."
license: GNU GPL v3
metadata:
  version: 1.3.2 # x-release-please-version
  owner: mattriley
  category: writing
  audience: general-coding-agent
  maturity: stable
  kind: task
---

# Writing and editing

## Use this skill when

The deliverable is reader-facing writing: a new or restructured document, iterative co-authoring, a prose readability audit, or short copy review. This includes polishing another skill's output.

## Do not use this skill when

- Route implementation, rollout, or reviewer-gated plans to [`implementation-review`](../implementation-review/SKILL.md), rough execution briefs to [`reverse-prompt`](../reverse-prompt/SKILL.md), and GitHub profile or repo setup to [`github-presence`](../github-presence/SKILL.md).
- Code, config, generated files, or structured workflow handoffs are the primary output.

## Inputs to gather

Confirm audience, publishing surface, document or strings, review versus rewrite, and tone, length, or structure constraints. Check existing notes, templates, and paired fields such as title and description.

## First move

Choose one mode by deliverable and read its matching reference. Combine modes only on request, drafting first and auditing once the structure or field set is stable.

## Workflow

- **`draft` — create or restructure a document.** Confirm the document type and propose an audience-appropriate outline before writing sections. Iterate unless asked for a full first pass. Give the complete draft a fresh-reader review.
- **`co-author` — develop a shared document over several rounds.** Follow `references/doc-coauthoring.md` and start with `assets/doc-coauthoring-document-scaffold-template.md`. Gather context (`references/doc-coauthoring-stage-1-context-gathering.md`), refine structure and content (`references/doc-coauthoring-stage-2-refinement-structure.md`), then test with real readers (`references/doc-coauthoring-stage-3-reader-testing.md`). Record feedback in `assets/doc-coauthoring-feedback-capture-template.md`.
- **`readability-audit` — assess settled prose.** Read the full document before judging sentences. Quote evidence for specific issues and report a Flesch Reading Ease score. Keep terms the intended audience expects.
- **`metadata-audit` — review short strings.** Batch related titles, descriptions, bios, taglines, or blurbs. Check front-loading, concreteness, filler, duplication, and truncation on the target surface. Suggest a concrete rewrite for each significant failure.

## Guardrails

Don't redesign a settled document during a readability audit or apply long-form prose tests to metadata. Keep review-only feedback separate from edits.

## Validation

Check the result against the selected mode and audience: outline fit and reader feedback for documents, quoted findings and score for prose, or terse grouped recommendations with rewrites only where needed for metadata.

## Examples

- Draft a customer migration guide from API v2 to v3.
- Audit a dense README for non-engineers.
- Check 12 OpenAPI descriptions for clarity and truncation.

## Reference files

- Read `references/doc-types-and-boundaries.md` when the task sounds like document work but may belong to another skill.
- Read `references/doc-coauthoring.md` for the co-author mode's staged workflow.
- Read `references/review-loop.md` when a complete draft needs a fresh-reader pass before handoff.
- Read `references/readability-audit.md` when running a prose audit on multi-paragraph text.
- Read `references/metadata-audit.md` when auditing titles, descriptions, bios, taglines, or similar short strings.
