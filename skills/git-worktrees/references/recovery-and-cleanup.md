# Git worktrees recovery and cleanup

Start with `git worktree list --porcelain`, `git branch --all` and, inside the worktree, `git status`.

| Problem | Recovery |
| --- | --- |
| Worktree path was deleted manually | `git worktree prune`, then confirm with `git worktree list` |
| Worktree is on the wrong branch | Check `git status`. If clean, `git switch <expected-branch>`; if not, commit or stash first |
| Branch is checked out in another worktree | Use that worktree, or create a new branch with `git switch -c <new-branch>` |
| Removal fails because of uncommitted changes | Inspect `git status`, then commit, stash or, with the user's agreement, discard. Do not reach for `--force` |

The stash is shared by every worktree of a repository. Name entries with `git stash push -u -m "<tag>"` and restore that entry, not the top one.

## Safe cleanup sequence

1. Verify the branch has been pushed or merged if needed.
2. Ensure the worktree is clean with `git status`.
3. From another checkout, run `git worktree remove <path>`.
4. Optionally delete the merged branch with `git branch -d <branch>`.
5. Prune stale metadata with `git worktree prune`.
