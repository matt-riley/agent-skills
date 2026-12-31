---
name: test-driven-development
description: "Use when the user explicitly asks for test-driven development (TDD), a red-green-refactor cycle, or test-first implementation — not for general feature work, bug fixes, or refactoring unless TDD discipline is specifically requested."
license: GNU GPL v3
metadata:
  version: 1.1.1 # x-release-please-version
  category: workflow
  audience: general-coding-agent
  maturity: draft
  kind: task
---

# Test-Driven Development

## Use this skill when

The user explicitly requests test-first implementation or a red-green-refactor cycle.

## Do not use this skill when

For a verification-only request, rerun the existing checks. Skip TDD for research, prose, non-executable configuration or projects that prohibit automated tests.

## Inputs to gather

Expected behavior, acceptance criteria, edge cases and the repository’s test runner and conventions.

## First move

Pick one observable outcome. Write a minimal test against the public interface before production code.

## Workflow

1. **Red:** Run that test. Confirm the failure demonstrates the missing behavior, not a syntax, fixture or setup error. If it passes, investigate before changing production code.
2. **Green:** Implement only the behavior needed to pass. Rerun the same test.
3. **Refactor:** Improve names and remove duplication only while green. Rerun after each step.
4. Repeat for the next behavior, including failure paths.

## Guardrails

Keep one logical outcome per test. Mock external dependencies, not the behavior under test. If you implemented first, set aside only your own premature change and restart test-first. Never discard someone else’s work.

## Validation

Run the affected package suite on the final revision. Report the red and green evidence, exit status, warnings, skips and any remaining gaps. Check coverage if tracked; a green run with no matching tests proves nothing.

## Examples

- **Adding a new validator:**
  Write a failing test: `expect(validateEmail('')).toBe(false)` → implement `validateEmail()` until it passes → add edge-case tests for malformed inputs.

- **Reproducing a bug before fixing it:**
  Write `expect(parseAmount('£1,000.00')).toBe(1000)` → confirm it fails → fix `parseAmount()` → confirm it passes.

- **Pinning behavior before refactoring:**
  Capture current return values in a test suite → refactor the implementation → verify all tests still pass.

See [`references/tdd-scenarios.md`](references/tdd-scenarios.md) for full TypeScript-focused walkthroughs.

## Reference files

- [`references/tdd-scenarios.md`](references/tdd-scenarios.md) — Scenario walkthroughs with TypeScript code examples (500–800 words).
