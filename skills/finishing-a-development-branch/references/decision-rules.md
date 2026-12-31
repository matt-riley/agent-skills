# Decision rules

## Gate

| State | Action |
|-------|--------|
| Applicable tests pass on the final revision, no uncommitted tracked changes | Offer the four options |
| Tests failing, skipped or not run | Run, fix or report them. **Do not offer options 1-3** |
| User wants to abandon a failing branch | Option 4 stays available |
| Uncommitted tracked changes | Ask the user to commit or stash |
| Untracked files | Report them; removing the worktree would delete them |
| User already chose an option | Carry it out without asking again |
| User wants something else | Clarify, and escalate if outside these paths |

## Options

Run options 1 and 4 from the primary checkout: Git cannot delete a branch that is checked out, or switch to a base that another worktree holds. Remove the worktree before the branch.

| Option | Commands | Worktree | Verify |
|--------|----------|----------|--------|
| 1. Merge locally | `git checkout <base>`, `git pull`, `git merge <feature>`, rerun tests, then remove the worktree and `git branch -d <feature>` | Remove, only after the merge and tests succeed | Base contains the branch, tests pass on base, branch and worktree are gone |
| 2. Push and create PR | `git push -u origin <feature>`, `gh pr create --base <base>` with summary and test evidence | Keep for review follow-up | PR URL, right base |
| 3. Keep as-is | None | Keep | Report branch, path and whether it is pushed; remind the user that integration is pending |
| 4. Discard | After typed `discard`: remove the worktree, then `git branch -D <feature>` | Remove | Branch and worktree are gone |

- Before asking for `discard`, show what will be lost: `git log --oneline <base>..<feature>` and `git status --short`.
- Remove worktrees with `mr_worktree_remove` where the harness provides it, `wt remove`, or `git worktree remove <path>`. With Worktrunk, `wt merge` can perform option 1.
- If a cleanup target is already gone, report that and continue.
- Do not repeat the full test suite for options 2 and 3 if it already passed on this revision.
