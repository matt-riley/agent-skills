---
name: go-error-patterns
description: "Use when Go error-handling design or function-type mismatches surface — including `func(string) error` vs concrete constructors, package-local type aliases, or concrete-vs-interface error choices, but not when the immediate task is a build or test failure."
license: GNU GPL v3
metadata:
  version: 1.1.1 # x-release-please-version
  category: workflow
  audience: general-coding-agent
  maturity: draft
  kind: task
---

# Go error patterns

## Use this skill when

Resolve Go constructor/helper signature mismatches, choose `error` vs concrete returns, normalize shared helper or DTO aliases, or decide Lambda/binary boundaries by product area.

## Do not use this skill when

- The immediate blocker is `go build`, `go test ./...`, `govulncheck`, toolchain or CI parity: [`testing-workflows`](../testing-workflows/SKILL.md).
- Untrusted API input needs runtime validation or typing: [`schema-boundary-typing`](../schema-boundary-typing/SKILL.md).
- The cause is unknown: [`systematic-debugging`](../systematic-debugging/SKILL.md).

## Inputs to gather

Exact helper signature or compiler error, constructor type, owning package, nearby wrappers and caller requirements. For deployment questions, identify the existing split by area.

## First move

Compare the declared function types directly. Go functions aren't covariant: even when `*DomainError` implements `error`, `func(string) *DomainError` isn't `func(string) error`.

## Workflow

1. Adapt the constructor locally at the call site: `func(s string) error { return NewDomainError(s) }`. Match the helper's exact signature.
2. Return `error` and keep concrete pointers internal unless callers need concrete-only methods.
3. Use the owning package's type directly, e.g. `optional.String` instead of `type OptionalString = optional.String`.

## Outputs

State the contract or deployment decision, the smallest compilable change and any handoff to testing, schema validation or debugging.

## Guardrails

Keep aliases only as explicit temporary compatibility shims. Keep one Lambda or binary per area/category unless the user explicitly requests a merge.

## Validation

Verify signatures meet caller needs and former alias users import the owning package directly. After edits run the relevant `go build` or `go test` for the touched package.

## Examples

- "How can I pass `func(string) *ValidationError` to a helper expecting `func(string) error`?"
- "Should investment and protection stay separate Lambdas in this Go rewrite?"

## Reference files

- [`references/error-constructor-patterns.md`](references/error-constructor-patterns.md) — closure and alias examples, concrete-vs-interface decision table.
