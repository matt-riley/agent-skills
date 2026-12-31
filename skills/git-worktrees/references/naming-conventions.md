# Naming conventions

Prefer repository conventions when they differ. Use one worktree per task, agent lane or experiment.

| Kind | Use for | Branch | Raw Git path | Typical life |
| --- | --- | --- | --- | --- |
| Task | One reviewable change | `task/<task-id>` | `.worktrees/<task-id>` | Hours to 2 days |
| Agent lane | Ongoing work by one agent | `agent/<agent-id>` | `.worktrees/agent/<agent-id>` | Days to weeks |
| Temp | Throwaway experiment | none, or `temp/<purpose>` | `.worktrees/temp/<purpose>` | Hours |

With Worktrunk the path comes from `worktree-path`, so `task/issue-812` becomes `.worktrees/task-issue-812`.

IDs are lowercase, filesystem-safe, stable, short and descriptive: `issue-812-auth-timeout`, `gha-cache-parity`, `hotfix-v2-4-1-login`. Date temp names to avoid collisions: `temp/debug-2025-04-21`. If the repository uses another branch prefix (`feature/`, `fix/`, `chore/`), keep the ID and change the prefix.

## Never commit `.worktrees/`

Add `.worktrees/` to `.gitignore`, or to `.git/info/exclude` if you should not change tracked files. Check it before creating the first worktree:

```bash
git check-ignore .worktrees/   # prints the path when ignored
git reset .worktrees/          # unstage it if it was added
```

If the harness provides `mr_worktree_create`, `mr_worktree_status` and `mr_worktree_remove`, they take the same IDs.
