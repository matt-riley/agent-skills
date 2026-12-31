---
name: agent-supply-chain
description: "Use this skill when generating SHA-256 integrity manifests for agent plugins, verifying that installed plugins match their manifests, detecting tampered files, auditing dependency pinning, or building provenance chains for plugin promotion."
license: GNU GPL v3
metadata:
  version: 2.0.1 # x-release-please-version
  category: workflow
  audience: general-coding-agent
  maturity: draft
  kind: task
---
# Agent Supply Chain Integrity

## Use this skill when

Verify agent plugins, MCP servers or tool packages against published manifests, audit dependency pins or establish provenance for signing and promotion.

## Do not use this skill when

Skip local scripts without distributable files or a promotion path. Use `agent-governance` for runtime tool allowlists and policy enforcement.

## Inputs to gather

Inventory packages the runtime loads, existing manifests, CI configuration and promotion stages (dev → staging → production).

## First move

Distinguish verification from baseline creation. For a read-only check, compare current hashes with the existing manifest using [Pattern 2](references/integrity-patterns.md#pattern-2-verify-integrity). Do not regenerate the baseline or modify plugin files.

## Workflow

1. For a new baseline or intentional change, generate `INTEGRITY.json` **after code review** using [Pattern 1](references/integrity-patterns.md#pattern-1-generate-integrity-manifest). Hash source files with SHA-256 and include a chain hash for the package. Exclude build artifacts, `.git`, `__pycache__` and `node_modules`.
2. Keep the manifest in source control beside the package, include it in the PR and document regeneration for operators.
3. Add verification to the existing CI pipeline before deployment. Fail on `MISSING`, `MODIFIED` or `UNTRACKED` files.
4. Audit unpinned and vulnerable dependencies on every upgrade. Pin all versions so installs don't silently pull different code.
5. Run `promotion_check()` before release: require verified integrity, all required files and pinned dependencies.

## Outputs

Report file discrepancies by category, dependency findings with severity and fixes, and pass/fail for each promotion check.

## Guardrails

Fail closed on errors, mismatches or inconclusive checks. Never load an unverified plugin in production or promote an artifact without a passing gate.

## Validation

On a fresh test plugin, confirm `generate_manifest()` writes the correct file count and clean CI verification exits 0. Modify a tracked file and add an untracked file; rerun `verify_manifest()` and expect `MODIFIED: <file>` and `UNTRACKED: <file>`. Confirm failed checks block promotion.

## Examples

- Reviewed package: `generate_manifest("my-agent-plugin/")`.
- Deployed package: `verify_manifest("my-agent-plugin/")` against the reviewed baseline.

## Reference files

- [`references/ci-integration.md`](references/ci-integration.md) — GitHub Actions workflow template for manifest verification in CI
- [`references/integrity-patterns.md`](references/integrity-patterns.md) — Python examples for manifest generation, verification, dependency audits, and promotion gates
