# Worktrunk hooks reference

Checked against `wt` 0.86.0; see `wt hook --help` for the installed version. Preview with `wt hook <type> --dry-run`, and add `-v` to print the resolved variables.

## Hook types

`pre-*` hooks block, and a non-zero exit aborts the operation. `post-*` hooks run in the background; find their logs with `wt config state logs`.

| Hook | Runs | Use for |
| --- | --- | --- |
| `pre-switch` | In the source worktree, before any switch | Gate or prepare |
| `post-switch` | After any switch | Update tooling |
| `pre-start` | Once in a new worktree, before `post-start` and `--execute` | Installs that later steps need |
| `post-start` | Once in a new worktree, in the background | Dev server, long builds, copying caches |
| `pre-commit` | Before any Worktrunk commit | Format, lint |
| `post-commit` | After the commit; skipped when a merge removes the worktree | Notify, trigger CI |
| `pre-merge` | After rebase, before merge | Tests, lint |
| `post-merge` | In the target branch's worktree | Deploy, notify |
| `pre-remove` | In the worktree being removed | Save artifacts |
| `post-remove` | In the primary worktree | Stop servers, remove containers |

## Forms and complete example

- String: one command, `post-start = "npm ci"`.
- Table `[hook]`: named commands run concurrently.
- Pipeline `[[hook]]`: blocks run in order; names within a block run concurrently. A failing block stops the rest.

```toml
# .config/wt.toml
[[post-start]]
deps = "npm ci"

[[post-start]]
server = "npm run dev -- --port {{ branch | hash_port }}"

[pre-merge]
test = "npm test"
lint = "npm run lint"

[post-remove]
stop = "lsof -ti :{{ branch | hash_port }} -sTCP:LISTEN | xargs kill 2>/dev/null || true"
```

If an agent launched with `--execute` needs dependencies at once, put `deps` in `pre-start`, because `post-start` does not wait.

## Template variables

| Group | Variables |
| --- | --- |
| Worktree | `branch`, `worktree_path`, `worktree_name`, `commit`, `short_commit`, `upstream` |
| Operation | `base`, `base_worktree_path` (switch and create only); `target`, `target_worktree_path`; `pr_number`, `pr_url` (switch and create through `pr:N`) |
| Repository | `repo`, `repo_path`, `owner`, `remote_repo`, `primary_worktree_path`, `default_branch`, `remote`, `remote_url` |
| Execution | `cwd`, `hook_type`, `hook_name`, `args` |
| State | `vars.<key>`, set with `wt config state vars set` |

Undefined variables are errors, so guard optional ones: `{% if upstream %}...{% endif %}` or `{{ vars.env | default('dev') }}`. `branch` is undefined in a detached worktree. Values are shell-escaped, so do not add quotes around `{{ ... }}`.

## Filters

| Filter | Result |
| --- | --- |
| `sanitize` | Replaces `/` and `\` with `-` |
| `sanitize_db` | Lowercase `[a-z0-9_]` with a hash suffix, at most 48 characters |
| `sanitize_hash` | Filesystem-safe name; adds a hash suffix when sanitizing changed it |
| `hash_port` | Stable port in 10000-19999. Two branches can collide |

Filters apply to expressions too: `{{ ("db-" ~ branch) | hash_port }}`.
