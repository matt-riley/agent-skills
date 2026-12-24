# GitHub Actions security audit

Repository:
Commit audited:
Scope: ten critical attack vectors only. This is not a comprehensive audit.

## Summary

- Findings:
- Vectors not checked:
- Highest-priority item:

## Results

| # | Vector | Result (pass / finding / not checked) | Evidence (file:line) |
| --- | --- | --- | --- |
| 1 | Template injection in run steps | | |
| 2 | Fork code executed with privileges | | |
| 3 | Fork-writable shared cache | | |
| 4 | Impostor or unreachable action SHA | | |
| 5 | Whole-context secrets dump | | |
| 6 | Attacker-controlled GITHUB_ENV or GITHUB_PATH write | | |
| 7 | pull-requests: write on an untrusted trigger | | |
| 8 | Credential files in caches or artifacts | | |
| 9 | Unverified remote code execution | | |
| 10 | Dependency install scripts in a job holding secrets | | |

## Findings

For each finding: vector, file and line, what an attacker could do, the secrets or permissions the job holds, and the smallest fix.

## Not checked

What could not be checked, and why.

## Fixes applied

Only if fixes were requested: the change, the lint result, and whether the workflow still behaves as intended.
