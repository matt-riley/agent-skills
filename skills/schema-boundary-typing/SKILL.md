---
name: schema-boundary-typing
description: "Introduce or refine runtime schema validation at untrusted boundaries so static TypeScript types stay truthful. Use when API, storage, or parsing input flows into typed code without runtime validation."
license: GNU GPL v3
metadata:
  version: 1.3.2 # x-release-please-version
  category: typescript
  audience: general-coding-agent
  maturity: stable
  kind: task
---

# Schema boundary typing

## Use this skill when

API input, parsed JSON, or stored records reach typed code without a matching runtime check. This includes `any` removal via [`typescript-any-eliminator`](../typescript-any-eliminator/SKILL.md) when narrowing requires validation.

## Do not use this skill when

The data is already validated and needs only type reuse, internal modeling, or compile-time coverage ([`type-test-authoring`](../type-test-authoring/SKILL.md)).

## Inputs to gather

Identify the entry point, expected shape, consumers, existing parsers or validators, and failure contract. Check invalid-payload tests for error conventions.

## First move

Trace the input to the first point that can reject it cleanly. Look for a parser already guarding that edge.

## Workflow

1. Model the external shape with the repo's validator. For a small, one-off boundary, use a local guard if sufficient.
2. Keep input `unknown` until validated. Parse once at the edge, preserving error mapping and caller behavior.
3. Derive or export the validated type from the schema where supported. Map to a separate domain type only if the repo already distinguishes it from transport data.
4. Pass the validated value inward; remove downstream casts and redundant checks.

## Guardrails

Never claim a precise type without runtime evidence. Don't add a schema library when the repo has a standard or a local guard suffices.

## Validation

- Test valid and invalid inputs. Check field paths, result objects, or thrown errors against the existing failure contract.
- Re-run typecheck and verify consumers use the validated type without casts.
- Update [`references/boundary-validation-scenarios.md`](references/boundary-validation-scenarios.md) when error conventions, schema tooling, or domain mapping change.

## Examples

- `Before`
  ```ts
  const payload: User = JSON.parse(raw);
  ```
  `After`
  ```ts
  const payload = UserSchema.parse(JSON.parse(raw));
  ```
- `Failure shape` (custom result wrapper when callers branch on success or failure)
  ```ts
  {
    ok: false,
    errors: [
      { path: ['body', 'email'], message: 'Invalid email address' },
    ],
  }
  ```
- `Before`
  ```ts
  export function readConfig(value: any) { return value.mode; }
  ```
  `After`
  ```ts
  export function readConfig(value: unknown) {
    return ConfigSchema.parse(value).mode;
  }
  ```

## Reference files

- [`references/schema-patterns.md`](references/schema-patterns.md) - patterns for schema-first validation, derivation, and transport-to-domain boundaries.
- [`references/boundary-validation-scenarios.md`](references/boundary-validation-scenarios.md) - compact checklist for success, failure, and error-shape validation at the boundary.
