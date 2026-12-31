# `wt merge` pipeline

`wt merge [target]` merges the current branch into the **local** target branch. It never fetches or pushes, so update the target first and push it yourself when authorized.

1. **Commit** uncommitted changes. When squashing, they go into the squash commit instead.
2. **Squash** all branch commits into one, with a [generated message](llm-commits-setup.md). Uncommitted changes are first backed up to `refs/wt-backup/<branch>`.
3. **Rebase** onto the target. A conflict stops the merge with the rebase left open.
4. **`pre-merge` hooks.** A failure aborts.
5. **Merge** by fast-forward.
6. **`pre-remove` hooks.** A failure aborts.
7. **Cleanup** removes the worktree and branch.
8. **`post-remove` and `post-merge` hooks** in the background.

Uncommitted and untracked files are committed by default, so check `git status` first.

| Flag | Effect |
| --- | --- |
| `--no-squash` | Keep individual commits |
| `--no-commit` | Skip both commit and squash; needs a clean tree |
| `--no-rebase` | Skip rebase; the target must be able to fast-forward |
| `--no-remove` | Keep the worktree |
| `--no-ff` | Create a merge commit |
| `--stage <all\|tracked\|none>` | What to stage before committing (default `all`) |
| `--format=json` | Structured result |
| `--yes` | Skip approval prompts; only for automation whose hooks were reviewed |

## `wt step`

Run stages one at a time: `commit`, `squash`, `rebase`, `push`. **`wt step push` fast-forwards the local target branch; it does not push to a remote.** `copy-ignored` copies gitignored files from the primary worktree, and `prune` removes merged worktrees and branches.
