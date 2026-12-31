---
name: typescript-any-eliminator
description: Use when TypeScript source contains explicit `any` in application code, shared helpers, DTOs, or API layers that should be narrowed without changing runtime behavior — or when a reviewer or lint rule flags unsafe `any` usage.
license: GNU GPL v3
metadata:
  version: 1.2.0 # x-release-please-version
  category: typescript
  audience: general-coding-agent
  maturity: draft
  kind: task
---

# TypeScript any eliminator

## Use this skill when

Narrow explicit `any` in TypeScript application code, helpers, DTOs, or API layers without changing runtime behavior, including lint or review findings.

## Do not use this skill when

- The task requires broad type redesign or behavior changes. Leave generated code, vendor declarations, and intentionally permissive boundaries outside the requested scope alone.
- Repo-wide strictness rollouts and fallout (`noUncheckedIndexedAccess`, `exactOptionalPropertyTypes`, `strictNullChecks`) need compiler triage, not `any` replacement. Use [`tsc-error-triage`](../tsc-error-triage/SKILL.md) for index, optional-property, or null-narrowing errors.

## Inputs to gather

Inventory `any` sites, adjacent types, callers, trust boundaries, tests, and local lint or narrowing conventions.

## First move

Baseline the repo typecheck (`tsc --noEmit` or equivalent) if available. Start with the smallest self-contained site and trace the value from producer to consumers.

## Workflow

1. Prefer inference or an existing domain type, DTO, schema, parser, or helper. Check the reference patterns before defining a local type.
2. Use a constrained generic for linked input/output types or a union for known alternatives. Discriminate variants where possible.
3. For untrusted values, keep `unknown` and narrow with a guard or validator. If new runtime validation is required, hand off to [`schema-boundary-typing`](../schema-boundary-typing/SKILL.md) and the boundary owner.
4. Update only callers needed for consistency. Report any intentionally permissive boundary left in place and why.

## Guardrails

Never relocate `any`, cast through `as unknown as`, or substitute an unjustified `object` or `Function`. Stop at an honest guarded boundary rather than inventing precision or widening into a refactor.

## Validation

- Rerun typecheck and targeted tests. Confirm each replacement narrows actual usage without changing runtime behavior.
- Send remaining compiler failures to `tsc-error-triage`. Once stable, use [`type-test-authoring`](../type-test-authoring/SKILL.md) for inference or assignability regressions.

## Examples

- `Before`
  ```ts
  export function read(input: any) {
    return input.user.id;
  }
  ```
  `After`
  ```ts
  export function read(input: unknown) {
    if (!isUser(input)) throw new Error("invalid user");
    return input.user.id;
  }
  ```
- `Before`
  ```ts
  type Payload = Record<string, any>;
  ```
  `After`
  ```ts
  type Payload = Record<string, unknown>;
  ```

## Reference files

- [`references/replacement-patterns.md`](references/replacement-patterns.md) - before/after replacement patterns, including generic keyed access and `unknown` plus type-guard examples.
- [`references/boundary-triage.md`](references/boundary-triage.md) - how to choose between existing types, unions, `unknown`, guards, and validators.
- [`references/unsafe-shortcuts-to-avoid.md`](references/unsafe-shortcuts-to-avoid.md) - anti-patterns that hide type problems instead of fixing them.
