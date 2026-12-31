---
name: tsc-error-triage
description: "Diagnose and resolve TypeScript compiler errors by finding the smallest root-cause fix before editing call sites. Use when tsc failures burst after a refactor, upgrade, or config change and leaf-by-leaf patching would be wasteful."
license: GNU GPL v3
metadata:
  version: 1.3.2 # x-release-please-version
  category: typescript
  audience: general-coding-agent
  maturity: stable
  kind: task
---

# TSC error triage

## Use this skill when

Concrete `tsc` failures need diagnosis, especially after a refactor, dependency upgrade, strictness change, or module-resolution change.

## Do not use this skill when

- There's no meaningful typecheck or compiler signal, or the goal is broad type redesign.
- The task is changing strictness, project references, or module resolution: use [`tsconfig-hardening`](../tsconfig-hardening/SKILL.md). For an incomplete `tsc -b` / `composite` workspace migration, see archived [`project-references-migration`](../archived/project-references-migration/SKILL.md).

## Inputs to gather

Find the failing files, their `tsconfig` chain, affected packages, likely recent change, and repo or workspace typecheck script.

## First move

Run that script and save full diagnostics. If unclear, use `tsc --noEmit` for a single project or `tsc -b` for project references. Then group them (path relative to this skill's directory, so resolve it from there):

```bash
npx tsc --noEmit --pretty false > before.txt
python3 scripts/group_tsc_errors.py before.txt
```

Keep the output file outside the repo or delete it afterwards.

## Workflow

1. Start from the grouped list, which puts config, syntax, module and declaration errors before leaf errors. The order is a heuristic: confirm by symbol, module or config boundary which error could explain many others.
2. Inspect the defining type, exports, imports, generic constraints, and nearby helpers. If config drift is causal, switch to `tsconfig-hardening`.
3. Make the smallest truthful source fix. Rerun the same command into `after.txt`, then run `group_tsc_errors.py after.txt --before before.txt` to see which failures disappeared and which are new before touching remaining call sites.

## Guardrails

- **Never patch leaf errors while a shared root cause is unresolved.**
- Preserve runtime behavior. Don't silence errors with `any`, `@ts-ignore`, or unsafe assertions unless the repo documents that escape hatch.

## Validation

- Confirm `tsc` itself exits 0 or targeted errors are gone, no new error class appeared nearby, and relevant tests pass.
- Once stable, use [`type-test-authoring`](../type-test-authoring/SKILL.md) for compile-time regression coverage.
- Add recurring causes or downstream failure patterns to [`references/triage-scenarios.md`](references/triage-scenarios.md).

## Examples

- `tsc --noEmit` reports:
  ```text
  src/use.ts(8,12): error TS2345: Argument of type 'string' is not assignable to parameter of type 'number'.
  src/index.ts(3,1): error TS2305: Module '"./api"' has no exported member 'makeId'.
  ```
  Fix the missing export or shared generic first; the argument errors are downstream noise.
- `High-fanout fix`
  ```ts
  export function parseId(value: string | undefined): string {
    if (!value) throw new Error('missing id');
    return value;
  }
  ```
  One shared helper like this can collapse dozens of leaf errors once its return type is truthful.
- `Before`
  ```ts
  export const toId = (value) => value.toString();
  ```
  `After`
  ```ts
  export const toId = (value: string | number) => value.toString();
  ```

## Reference files

- [`scripts/group_tsc_errors.py`](scripts/group_tsc_errors.py) - groups and compares `tsc` output; it does not read source.
- [`references/error-patterns.md`](references/error-patterns.md) - common compiler error families, likely root causes, and preferred first checks.
- [`references/triage-scenarios.md`](references/triage-scenarios.md) - compact scenario matrix for root-cause-first compiler triage.
