# Parallel agent recipes

## Create a worktree and launch an agent

```sh
alias wsc='wt switch --create --execute=claude'
wsc feature-auth -- 'Add JWT authentication'
wsc fix-pagination -- 'Fix the off-by-one in page cursor'
```

`wt list` shows each lane's status, where 🤖 means working and 💬 means waiting for input. `wt list --full --branches` adds CI, summaries and branches without worktrees.

## Dev server per worktree

Use the [complete hook example](hooks-reference.md#forms-and-complete-example), which starts a server on `{{ branch | hash_port }}` and stops it on removal. Add `[list] url = "http://localhost:{{ branch | hash_port }}"` to show each URL in `wt list`, dimmed when nothing is listening.

## Database per worktree

The first step stores names and ports as branch variables, and later steps read them. Keys allow only lowercase letters, digits and hyphens.

```toml
# .config/wt.toml
[[post-start]]
set-vars = """
wt config state vars set container={{ repo }}-{{ branch | sanitize }}-postgres
wt config state vars set port={{ ("db-" ~ branch) | hash_port }}
wt config state vars set db-url=postgres://postgres:dev@localhost:{{ ("db-" ~ branch) | hash_port }}/{{ branch | sanitize_db }}
"""

[[post-start]]
db = """
docker run -d --rm \
  --name {{ vars.container }} \
  -p 127.0.0.1:{{ vars.port }}:5432 \
  -e POSTGRES_DB={{ branch | sanitize_db }} \
  -e POSTGRES_PASSWORD=dev \
  postgres:16
"""

[pre-remove]
db-stop = "docker stop {{ vars.container }} 2>/dev/null || true"
```

Read the URL from a shell with `DATABASE_URL=$(wt config state vars get db-url) npm start`. The container uses `--rm`, so removing the worktree deletes its data.

## Avoid cold starts

Copy gitignored files from the primary worktree before installing:

```toml
[[post-start]]
copy = "wt step copy-ignored"

[[post-start]]
install = "npm ci"
```

`npm ci` deletes `node_modules`, so for npm the copy helps only with other caches and files such as `.env`. To limit the copy, list patterns in `.worktreeinclude` at the repo root; files must also be gitignored.

## Branch state

```sh
wt config state vars set env=staging            # read in hooks as {{ vars.env | default("dev") }}
wt config state marker set "🚧"                 # status marker in wt list
wt config state marker set "✅" --branch feature
wt config state marker clear
```
