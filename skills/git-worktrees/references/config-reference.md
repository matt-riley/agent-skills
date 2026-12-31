# Worktrunk configuration reference

Checked against `wt` 0.86.0. `wt config --help` lists every key for the installed version, and `wt config show` prints active values and file paths.

| File | Location | Scope | Committed? |
|------|----------|-------|------------|
| User config | `~/.config/worktrunk/config.toml` (or `$XDG_CONFIG_HOME`) | All repos | No |
| Project config | `.config/wt.toml` | Single repo | Yes; its hooks need approval on first run and after each change |

## User config

Recommended start for agent harnesses:

```toml
# Keep worktrees inside the repo. The default is a sibling: "{{ repo_path }}/../{{ repo }}.{{ branch | sanitize }}"
worktree-path = "{{ repo_path }}/.worktrees/{{ branch | sanitize }}"

[commit.generation]
command = "..."   # see llm-commits-setup.md

[list]
summary = true    # LLM branch summaries; shown with --full
```

Path templates accept `repo_path`, `repo`, `owner`, `remote_repo` and `branch`, with the filters in [hooks-reference.md](hooks-reference.md#filters). For a central directory use `"~/worktrees/{{ repo }}/{{ branch | sanitize }}"`.

Other settings, shown with defaults:

```toml
[list]
full = false       # always show CI and summaries
branches = false   # include branches without worktrees
remotes = false    # include remote-only branches
timeout-ms = 0     # wall-clock budget; 0 disables

[commit]
stage = "all"      # or "tracked", "none"

[merge]
squash = true      # one commit
commit = true      # commit uncommitted changes first
rebase = true      # rebase onto target
remove = true      # remove worktree after merge
verify = true      # run hooks
ff = true          # false creates a merge commit

[remove]
delete-branch = true

[switch]
cd = true

[switch.picker]
# pager = "delta --paging=never"

[step.copy-ignored]
exclude = []       # added to the built-in excludes
# include = [".env"]  # used in place of .worktreeinclude
```

Per-project overrides replace scalar values and append hooks and aliases:

```toml
[projects."github.com/user/repo"]
worktree-path = "{{ repo_path }}/.worktrees/{{ branch | sanitize }}"
list.full = true
merge.squash = false
```

## Project config

- Hooks: see [hooks-reference.md](hooks-reference.md).
- URL column in `wt list`: `[list]` with `url = "http://localhost:{{ branch | hash_port }}"`.

## Aliases

Either file can define commands that run as `wt <name>`:

```toml
[aliases]
open = "open http://localhost:{{ branch | hash_port }}"
```
