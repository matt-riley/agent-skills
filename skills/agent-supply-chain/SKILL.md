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

Distinguish verification from baseline creation. For a read-only check, compare current hashes with the existing manifest. Do not regenerate the baseline or modify plugin files:

```bash
python3 scripts/integrity.py verify <plugin-dir>
```

The path is relative to this skill's directory, so resolve it from there. Exit codes: 0 pass, 1 findings, 2 a check that could not be completed.

## Workflow

1. For a new baseline or intentional change, run `integrity.py generate <plugin-dir>` **after code review**. It writes `INTEGRITY.json` with a SHA-256 hash per file and a chain hash for the package. Replacing an existing manifest needs `--force`.
2. Keep the manifest in source control beside the package, include it in the PR and document regeneration for operators.
3. Add verification to the existing CI pipeline before deployment, as in [CI integration](references/ci-integration.md). Fail on `MISSING`, `MODIFIED` or `UNTRACKED` files.
4. On every upgrade, run `integrity.py audit <plugin-dir>` to list unpinned dependencies: without exact pins, two installs can pull different code. It does not look up vulnerabilities, so also run the ecosystem's tool, such as `npm audit` or `pip-audit`.
5. Before release, run `integrity.py gate <plugin-dir>`. It requires verified integrity, all required files (`--require FILE`) and pinned dependencies. The gate reads manifests, not lockfiles, so a range such as `^1.2.0` fails even when a lockfile pins it. That is deliberate: a package installed from its manifest ignores your lockfile. Pin the version; do not skip the gate.

## Outputs

Report file discrepancies by category, dependency findings with severity and fixes, pass/fail for each promotion check, and everything listed as `NOT CHECKED`.

## Guardrails

- Fail closed on errors, mismatches or inconclusive checks. Never load an unverified plugin in production or promote an artifact without a passing gate.
- The manifest is not a signature. Anyone who can change the package can regenerate it, so verify deployed copies with `--manifest <trusted copy>`, such as the one from the reviewed commit.

## Validation

On a throwaway copy, generate a manifest, confirm the file count and that `verify` exits 0. Modify a tracked file and add an untracked one, then expect `MODIFIED: <file>`, `UNTRACKED: <file>` and exit 1. Confirm failed checks block promotion.

## Examples

- "Lock in `my-agent-plugin/` after review": `generate`, commit the manifest, then add CI verification.
- "Has the deployed plugin changed?": `verify` against the reviewed manifest, without regenerating it.

## Reference files

- [`scripts/integrity.py`](scripts/integrity.py) — `generate`, `verify`, `audit` and `gate`; `--help` lists exclusions and limits
- [`references/ci-integration.md`](references/ci-integration.md) — GitHub Actions steps for verification and promotion
- [`references/integrity-patterns.md`](references/integrity-patterns.md) — manifest format, audit rules and gate results
