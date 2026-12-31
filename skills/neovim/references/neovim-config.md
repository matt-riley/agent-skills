# Neovim config

Before editing, identify the config root, app name, lockfile, plugin manager, and the exact runtime behaviour to change. Follow the user's conventions: keep the existing plugin manager, and say so if a change overrides a keybinding or setting.

## Load the right config

- The working directory does not choose the config. Set `XDG_CONFIG_HOME` and `NVIM_APPNAME` explicitly, then confirm with `:echo stdpath("config")` before trusting any repro.
- `XDG_CONFIG_HOME` is the parent directory. For `~/.config/<app>`, use `~/.config`; pointing at the config itself can create a nested path and a stray lockfile.
- For an isolated headless repro, set `XDG_CONFIG_HOME`, `XDG_DATA_HOME`, `XDG_STATE_HOME`, and `XDG_CACHE_HOME` together. Partial isolation can leak synthetic plugins or lockfile entries into the live setup.

## Choose the smallest check that proves the change

| Change or symptom | Check |
| --- | --- |
| Dashboard, colours, statusline, first screen, intermittent startup errors | Real TTY; `--headless` can miss UI state, so empty output proves nothing |
| Scriptable startup, pack, or lockfile behaviour | Isolated headless run |
| Formatting and lint | `stylua --check .` and `selene .`, after excluding nested `.worktrees/**`, whose duplicate checkouts cause false failures |
| Plugin, completion, or LSP wiring | The config side effect, attached client, or reload on the path that failed |

## Wire plugins

- Keep wiring with the plugin, using `main = ...` or an explicit `config` function, not a central override table.
- Confirm the plugin manager has bootstrapped before calling plugin APIs. Lazy-load when startup time matters.
- Preserve explicit `false` when merging: test `~= nil`; `and`/`or` ternaries lose it.
- If a plugin keeps causing churn and the user no longer wants it, remove it cleanly rather than adding shims.

### `vim.pack`

- Use the full upstream repository URL and a verified branch, tag, ref, or version range. lazy.nvim shorthands, spec keys, and wildcard versions can install the wrong target.
- An installed package or available command does not prove its config ran. Check the side effect.
- A successful update does not prove the pinned ref is checked out. Compare the review output and the on-disk commit with the ref in the spec.

### Completion and LSP

- `blink.cmp`: pin `branch = "v1"` in lazy.nvim or `version = vim.version.range("^1")` in `vim.pack`, and confirm that review output compares against that ref.
- Blink with Copilot: get the attached Copilot client on each request. A cached client can be nil at startup or go stale.
- `blink.reload()` asserts on unknown providers. Check `blink.cmp.config.sources.providers` before calling it from `LspAttach`.
- Load helpers needed at shutdown on the LSP setup path. `LspAttach` may not run during teardown.

## API edge cases

- `vim.json.decode()` returns `vim.NIL` for JSON null. Normalise it before list operations.
- On Neovim 0.12+, `iter_matches()` capture slots are lists. Unwrap them before calling node methods such as `:range()`.
- `vim.ui.progress_status()` is already formatted for the statusline. Do not escape its `%` again.
- Extmark columns are 0-based and end-exclusive; `string.find()` positions are 1-based and inclusive. For `s, e = string.find(...)`, the range is `s - 1` to `e`.
