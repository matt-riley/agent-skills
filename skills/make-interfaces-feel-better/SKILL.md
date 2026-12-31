---
name: make-interfaces-feel-better
description: "Polish existing interfaces when the UI feels off through better radius, shadows, typography, motion, and micro-interactions. Use when asked to make an existing UI feel more refined, or to tighten hover, press, and enter/exit details."
license: GNU GPL v3
metadata:
  version: 1.3.2 # x-release-please-version
  category: frontend
  audience: general-coding-agent
  maturity: stable
  kind: task
---

# Make interfaces feel better

## Use this skill when

An existing UI “feels off” and needs concrete visual or interaction refinements, from typography and alignment to hover, press, and enter/exit feedback.

## Do not use this skill when

The primary task is new product design, flows, information architecture, accessibility compliance, semantics, keyboard/screen-reader behavior, or generic implementation. Skip if no UI, screenshot, component, or code is available to evaluate.

## Inputs to gather

Confirm the target surface, review-only vs implementation, and styling stack. Use available screenshots, recordings, or reported friction to narrow the issue.

## First move

Inspect the UI, shared primitives, tokens, and light/dark variants. Check root-level font smoothing, wrapping, and transition utilities where relevant. Separate structural redesign from local polish.

## Workflow

1. Identify the smallest visible issue in typography, spacing, hierarchy, surfaces, motion, or feedback. Read the corresponding reference before recommending changes.
2. Preserve component structure. Use existing tokens, utilities, and libraries; take concrete values from the references, especially for contextual icon animations and press scale.
3. Prefer CSS/native transitions. Check `package.json` for `motion` or `framer-motion` before recommending library patterns. Never add a dependency just for icon or state transitions.
4. For reviews and change reports, group findings by principle in a markdown table with **Before** and **After** columns. Show exact deltas, identify the file, selector, component, or property if unclear, and omit unchanged categories.

## Guardrails

- Preserve the visual system unless explicitly asked to change it.
- Shadows communicate depth; never substitute them for dividers or accessibility outlines.
- Never use `transition: all` or `will-change: all`. Limit `will-change` to demonstrated needs.

## Validation

Check the running UI for concentric nested radii, optical icon alignment, text wrapping, numeric alignment, image outlines, and hit areas. Verify subtle, interruptible motion and no unintended changes outside the target or across themes.

## Reference files

- [references/typography.md](references/typography.md) — text wrapping, font smoothing, tabular numbers
- [references/surfaces.md](references/surfaces.md) — border radius, optical alignment, shadows, image outlines, hit areas
- [references/animations.md](references/animations.md) — interruptible animations, enter/exit transitions, icon animations, scale on press
- [references/performance.md](references/performance.md) — transition specificity and `will-change` usage
