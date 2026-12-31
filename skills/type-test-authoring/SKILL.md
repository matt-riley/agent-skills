---
name: type-test-authoring
description: "Write compile-time type tests that protect public TypeScript APIs, inference behavior, and negative cases. Use when locking down generic helpers, utility types, or an inference regression with tsd, expectTypeOf, or @ts-expect-error fixtures."
license: GNU GPL v3
metadata:
  version: 1.3.2 # x-release-please-version
  category: typescript
  audience: general-coding-agent
  maturity: stable
  kind: task
---

# Type test authoring

## Use this skill when

Protect inference or assignability for public APIs, generics, or shared utility types, including a first regression fixture after [`typescript-any-eliminator`](../typescript-any-eliminator/SKILL.md) or [`schema-boundary-typing`](../schema-boundary-typing/SKILL.md) work.

## Do not use this skill when

A throwaway example suffices or the failure only appears at runtime. Use runtime tests (e.g. `test-driven-development`) for behavior that depends on data, environment, or filesystem state.

## Inputs to gather

Identify the exported or shared contract, motivating bug, valid and invalid calls, nearby runtime coverage, and type-test or fixture command.

## First move

Match the nearest type test and its helpers (`tsd`, `dtslint`, `expectTypeOf`, `expectAssignable`). Without a precedent, check installed tooling before falling back to a plain TypeScript fixture.

## Workflow

1. Show the expected public call shape. Start with one positive inference or assignability check and one negative case, covering the regression before expanding.
2. Keep one or two tiny cases inline near the API. For multiple cases or to keep runtime sources clean, use a dedicated `*.test-d.ts` or `*.type-test.ts` included in the existing typecheck.
3. Assert rejection with an existing non-assignability helper or a reasoned `@ts-expect-error`, never `@ts-ignore`.

## Guardrails

Don't introduce a new harness for a first fixture. Keep runtime logic out of type assertions. Stop at compile-time checks for static bugs; never substitute them for tests of changed runtime behavior.

## Validation

- Run the repo's type-test command or fixture typecheck (`tsc --noEmit` or equivalent). Verify valid calls infer the intended types and invalid ones fail for the intended reason, not unrelated diagnostics.
- Rerun adjacent runtime tests if behavior changed.
- Update [`references/type-test-scenarios.md`](references/type-test-scenarios.md) when fixture conventions change.

## Examples

- `expectTypeOf`
  ```ts
  expectTypeOf(parseUser({ id: 1 })).toEqualTypeOf<User>();
  // @ts-expect-error wrong shape
  parseUser({ id: "1" });
  ```
- `@ts-expect-error` fixture
  ```ts
  acceptsString("ok");
  // @ts-expect-error numbers are rejected
  acceptsString(123);
  ```

## Reference files

- [`references/assertion-patterns.md`](references/assertion-patterns.md) - common positive and negative assertion patterns for compile-time type testing.
- [`references/type-test-scenarios.md`](references/type-test-scenarios.md) - scenario checklist for choosing the lightest durable type-test structure.
