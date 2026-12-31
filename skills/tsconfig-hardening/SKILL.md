---
name: tsconfig-hardening
description: "Tighten and rationalize TypeScript configuration safely, especially when enabling stricter compiler checks incrementally. Use when enabling strict flags, untangling a tsconfig chain, or fixing module-resolution or emit config drift."
license: GNU GPL v3
metadata:
  version: 1.3.2 # x-release-please-version
  category: typescript
  audience: general-coding-agent
  maturity: stable
  kind: task
---

# Tsconfig hardening

## Use this skill when

Sequence stricter compiler checks, consolidate a `tsconfig` chain, or correct module-resolution, workspace, or emit drift.

## Do not use this skill when

- Only source errors remain after a config change, or one local type is wrong: use [`tsc-error-triage`](../tsc-error-triage/SKILL.md).
- The issue is confined to Babel, the bundler, or runtime tooling. Leave intentionally loose configs alone unless asked to harden them.
- For incremental `tsc -b` adoption across packages, see archived [`project-references-migration`](../archived/project-references-migration/SKILL.md).

## Inputs to gather

Trace active configs through `extends` and package overrides. Identify strictness flags, ESM/CJS usage, JS or declaration emit versus check-only mode, and typecheck, build, and test commands.

## First move

Inspect effective options with `tsc --showConfig` or equivalent. Record baseline compiler error counts before choosing one strictness or resolution issue.

## Workflow

1. Resolve duplicate or conflicting settings in the chain. Match paths, includes, excludes, module settings, and emit to the actual build. Separate config edits from source fixes.
2. Follow [`references/strictness-path.md`](references/strictness-path.md) in measured batches. Check package overrides before enabling the `strict` umbrella.
3. Separate `noUncheckedIndexedAccess` (collections and index signatures) from `exactOptionalPropertyTypes` (defaults and partial updates). Try `noImplicitOverride` after nullability work; it usually affects only inheritance hierarchies.
4. Document noisy flags deferred for later. Prefer a temporary, explicit package override to silent drift.

## Guardrails

- Don't enable multiple flags without measuring fallout. Preserve build outputs unless a packaging change was requested.
- Stop if strictness appears to require `module`, `moduleResolution`, `outDir`, or package-layout changes, or the diff no longer fits one diagnosis. Recheck the cause before widening scope.
- Freeze config and switch to `tsc-error-triage` on a burst of errors, failures beyond one or two local areas, unrelated packages failing, or source-only fixes.

## Validation

After each batch, rerun typecheck, build (especially for emit or declarations), and targeted tests. Compare with baseline and verify the runtime and package layout still match.

## Examples

Enable one check before considering `strict: true`:

```diff
 "compilerOptions": {
   "strict": false,
-  "noImplicitAny": false
+  "noImplicitAny": true
 }
```

Defer an inherited flag only in the package that isn't ready:

```diff
-  "extends": "../../tsconfig.base.json"
+  "extends": "../../tsconfig.base.json",
+  "compilerOptions": { "noImplicitOverride": false }
```

## Reference files

- [`references/strictness-path.md`](references/strictness-path.md) - a safe order for tightening common TypeScript compiler settings and related checks.
- [`references/hardening-scenarios.md`](references/hardening-scenarios.md) - scenario checklist for sequencing strictness work without widening scope.
