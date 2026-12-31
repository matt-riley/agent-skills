---
name: git-worktrees
description: "Set up and manage isolated git worktrees for parallel tasks and agent lanes, and configure or operate Worktrunk (wt) for worktree lifecycle, hooks, LLM commits, and parallel agent workflows. Use when worktree setup, recovery, or wt configuration is the real need, not generic planning or implementation guidance."
license: GNU GPL v3
metadata:
  version: 3.1.0 # x-release-please-version
  owner: mattriley
  category: git
  audience: general-coding-agent
  maturity: stable
  kind: task
---

# Git worktrees

## Use this skill when

- Create, recover or retire isolated checkouts for parallel tasks, agents or experiments without disturbing the primary checkout.
- Configure or operate Worktrunk (`wt`): paths, shell integration, hooks, LLM commits, branch summaries, `wt step`, merges or parallel lanes.

## Do not use this skill when

- A quick edit needs no isolation, Git state prevents worktree operations, or a disposable clone is preferred over shared object storage.
- Setup is incidental to planning, implementation or review (`implementation-review`).
- A prepared branch needs only PR/check handling ([`github-cli-pr-workflow`](../github-cli-pr-workflow/SKILL.md)) or an integration decision ([`finishing-a-development-branch`](../finishing-a-development-branch/SKILL.md)).

## Inputs to gather

Base ref (e.g. `origin/main`), task ID, naming conventions, preferred root, lifetime, PR/issue and cleanup expectations. For `wt`, identify the config, hook or lane goal, project stack and any requested LLM tool.

## First move

Run `wt --version` before any other `wt` command. On success, prefer Worktrunk throughout so hooks fire and lifecycle stays tracked. If specifically requested but missing, suggest `brew install worktrunk`; otherwise use raw Git.

## Workflow

1. Inspect `wt list` or `git worktree list` and `git branch --all`. Verify the repo root in nested checkouts or monorepos. Check for branch collisions, detached HEADs, stale registrations, sparse checkout, submodule or filesystem constraints as relevant.
2. Match branch and path to the task using repo conventions or [naming defaults](references/naming-conventions.md). Fetch and verify the base before branching.

### Worktrunk

Configure once per user/project; inspect first for config, hook or LLM requests:

- `wt config show` lists active files and settings. `wt config create` scaffolds `~/.config/worktrunk/config.toml`; `wt config create --project` scaffolds `.config/wt.toml`.
- Set user `worktree-path` to an in-repo `.worktrees/` template for harness compatibility. Optionally enable `[list] summary = true` for branch summaries.
- Configure `[commit.generation]` before relying on LLM messages. Put install, dev server, DB and CI hooks in the project config.

Create with `wt switch --create <branch> --base <ref>` or launch a parallel lane with `wt switch --create <lane> --execute=<agent>`. Expect automatic `post-start` hooks, including installs or server startup.

### Raw Git fallback

Use `git worktree add` for a dedicated task branch and checkout. For missing directories, wrong branches, stale entries or blocked removal, follow [recovery and cleanup](references/recovery-and-cleanup.md) before changing files.

### Work and integration

1. Verify directory and branch before edits. Keep edits, tests and commits inside that worktree. For configured LLM commits, use `wt step commit`.
2. For local integration prefer `wt merge [target]`: squash, rebase, validate via `pre-merge`, fast-forward the local target and clean up. It commits uncommitted and untracked files by default and does not fetch or push. Add `--no-squash` to retain individual commits, or when `[commit.generation]` is not configured.
3. Alternatively, push and open a PR. Handle [review comments](../review-comment-resolution/SKILL.md) and [CI failures](../github-actions-failure-triage/SKILL.md) in the same lane before cleanup.
4. After merge or deliberate retirement, use `wt remove` or `git worktree remove`. Prune stale metadata as needed.

## Guardrails

- Use one active worktree per independent task. Release or maintenance checkouts may be long-lived.
- Never remove a worktree without checking for uncommitted changes. Preserve local edits and wait for PR merge before PR cleanup.
- Never bypass project hooks without explicit justification.

## Validation

Confirm paths and branches in `wt list` or `git worktree list`, check `git status` inside the checkout and run repo checks there. For config or hook changes, verify the round trip:

```sh
wt config show                    # confirms settings loaded
wt switch --create test-wt-check  # creates worktree, fires hooks
wt list                           # confirms branch with status markers
wt remove test-wt-check           # cleans up
```

## Examples

- "Create `.worktrees/feature-auth-refactor` from `origin/main` without touching main."
- "Recover the wrong-branch worktree without losing edits."
- "Verify a `post-start` hook runs `npm ci` and starts a server on each lane's assigned port."
- "Check LLM message generation with `wt merge` in a throwaway worktree."

## Reference files

- [Naming conventions](references/naming-conventions.md) — lane types, IDs and ignoring `.worktrees/`
- [Recovery and cleanup guide](references/recovery-and-cleanup.md)
- [Worktrunk command equivalents](references/worktrunk-commands.md)
- [Worktrunk config reference](references/config-reference.md) — config keys with defaults
- [Worktrunk hooks reference](references/hooks-reference.md) — hook types, a complete example, template variables and filters
- [Worktrunk LLM commit setup](references/llm-commits-setup.md) — commands by tool and custom templates
- [Worktrunk merge pipeline](references/merge-pipeline.md) — `wt merge` pipeline, flags, and `wt step` sub-commands
- [Worktrunk parallel agent recipes](references/parallel-agents-recipes.md) — launch alias, server and database per worktree, cold starts, branch state
