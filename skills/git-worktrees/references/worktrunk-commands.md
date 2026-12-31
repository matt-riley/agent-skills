# Worktrunk command equivalents

| Task | Raw git | Worktrunk |
|------|---------|-----------|
| Create worktree | `git worktree add -b feat .worktrees/feat origin/main` | `wt switch --create feat --base origin/main` |
| Switch to worktree | `cd <path>` | `wt switch feat`, or `wt switch` for a picker |
| Check out a PR | `gh pr checkout 123` | `wt switch pr:123` |
| List worktrees | `git worktree list` | `wt list` (`--full` adds CI and summaries) |
| Commit or squash with a generated message | n/a | `wt step commit`, `wt step squash` |
| Merge and clean up | squash, rebase, fast-forward, remove | `wt merge [target]` ([pipeline](merge-pipeline.md)) |
| Remove worktree and merged branch | `git worktree remove .worktrees/feat && git branch -d feat` | `wt remove feat` |

- Without `--base`, `wt switch --create` branches from the default branch.
- `wt remove` refuses a dirty worktree and keeps an unmerged branch. `--force` deletes uncommitted files and `-D` deletes unmerged commits, so use them only after confirming that loss.
- All `wt` commands accept `-C <path>`.
