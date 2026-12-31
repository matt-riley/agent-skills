---
name: git-signing-troubleshoot
description: "Use when commits, tags, or pushes are blocked by GPG or SSH signing failures — including 1Password op-ssh-sign errors, failed to fill whole buffer, or misleading op whoami output, not when the main task is branch integration, PR handling, or secret-scan triage."
license: GNU GPL v3
metadata:
  version: 1.1.0 # x-release-please-version
  category: version-control
  audience: general-coding-agent
  maturity: draft
  kind: task
---

# Git signing troubleshoot

## Use this skill when

Local GPG or SSH signing blocks a commit, tag or push, or the trusted signer needs verification (especially 1Password `op-ssh-sign` and misleading `op whoami` output).

## Do not use this skill when

- Signing works: route integration or cleanup to [`finishing-a-development-branch`](../finishing-a-development-branch/SKILL.md), PRs or remote checks to [`github-cli-pr-workflow`](../github-cli-pr-workflow/SKILL.md).
- Secret scanning rejected the push: [`secret-scan-triage`](../secret-scan-triage/SKILL.md).
- The request is to bypass signing or substitute credentials.

## Inputs to gather

Repo and branch, exact failing command and error, affected operations, last signed success and whether failures follow an app lock.

## First move

Retry the actual authorized signed operation (`git commit`, `git tag -s` or `git push`). **Stop on success**: `op whoami` can report not signed in while the desktop app signs correctly.

## Workflow

1. Before changing config, run the read-only diagnosis (path relative to this skill's directory, so resolve it from there):

   ```bash
   python3 scripts/diagnose_signing.py <repo>
   ```

   It reports `gpg.format`, `gpg.ssh.program` and related settings with the scope that sets each, whether the signer exists at that path, and SSH agent state, without printing keys. Without Python, read `git config --get gpg.format` and `git config --get gpg.ssh.program`, then check that path. The retried Git command, not this report, decides whether signing works.
2. Restore only the intended trusted path if the signer path is wrong. Surface a repo-local override that conflicts with global config.
3. For 1Password, check the desktop app is open and unlocked and SSH agent integration is enabled. `op-ssh-sign: failed to fill whole buffer` indicates app/agent interop: ask the user to unlock the app and confirm agent settings.
4. If key metadata is necessary, request only non-secret fields: `op item get "<item>" --fields title,id`.

## Outputs

Report the signed operation's result, signing format and signer path checks performed, or the exact error and required user action.

## Guardrails

- Never suggest `--no-gpg-sign`, `git -c commit.gpgsign=false`, credential-helper swaps or alternate signing programs to get through.
- Never fetch the full SSH key item. Stop for user approval or repair if the trusted path remains blocked.

## Validation

After a fix, confirm trusted settings and executable path, then retry the same signed Git command. Verify any metadata query stayed fields-only.

## Examples

- "Diagnose `op-ssh-sign: failed to fill whole buffer` without disabling signing."
- "`op whoami` says signed out. Can Git still sign through 1Password?"

## Reference files

- [`scripts/diagnose_signing.py`](scripts/diagnose_signing.py) — read-only config, signer and agent report; `--help` lists what it cannot see.
- [`references/op-ssh-sign-diagnostics.md`](references/op-ssh-sign-diagnostics.md) — symptoms, fixes, false negatives and stop conditions.
