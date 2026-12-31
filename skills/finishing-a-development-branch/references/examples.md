# Examples

Each starts with: "I'm using the finishing-a-development-branch skill to complete this work."

## Merge locally

Tests pass (247) and the worktree is clean. The user picks option 1. From the primary checkout:

```bash
git checkout main
git pull
git merge feature/auth-jwt
npm test                            # retest on main
git worktree remove .worktrees/auth-jwt
git branch -d feature/auth-jwt
```

Report: "main now includes auth-jwt at `<sha>`; 247 tests pass there; branch and worktree removed."

## Push and create PR

```bash
git push -u origin fix/linting-errors
gh pr create --base main --title "fix: resolve linting errors" --body "Resolves #123. Tests: 890 passed."
```

Report: "PR #456 created: `<url>`. The worktree stays for review follow-up."

## Keep as-is

No commands. Report: "Branch `explore/experimental-feature` (local only, not pushed) stays at `.worktrees/experimental-feature`. Integration is still pending."

## Discard

12 tests fail, so options 1-3 are blocked and only discard is offered. List the commits and uncommitted files that would be lost, and wait for the user to type `discard`. Then, from the primary checkout:

```bash
git worktree remove .worktrees/failed-approach   # refuses if dirty; add --force only if those files were in the confirmed list
git branch -D experiment/failed-approach
```

Report: "Branch and worktree discarded; last commit was `<sha>`."
