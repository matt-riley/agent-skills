---
name: neovim
description: "Edit, debug, and validate Neovim Lua configurations, and develop, test, and release Neovim Lua plugins. Use for init.lua and plugin-manager work (vim.pack, lazy.nvim), LSP/completion wiring, treesitter, startup behavior, or for building plugins with plenary tests, GitHub Actions CI, vimdoc, and release automation."
license: GNU GPL v3
metadata:
  version: 1.1.1 # x-release-please-version
  category: neovim
  audience: general-coding-agent
  maturity: stable
  kind: task
---

# Neovim

## Use this skill when

- **Config:** Edit or debug `init.lua`, `lua/`, `after/`, plugin managers (`vim.pack`, lazy.nvim), specs, lockfiles, LSP/completion, treesitter, startup, or a checkout loading the wrong config or plugin version.
- **Plugin:** Scaffold, extend, debug, test, document, or release a Neovim Lua plugin, including module loading, autocommands, commands, keymaps, and CI.

## Do not use this skill when

The task is general Lua outside Neovim or non-Neovim documentation (use [`writing-and-editing`](../writing-and-editing/SKILL.md) for the latter).

## Inputs to gather

For plugin work, identify the name, repo, entry point (`lua/<plugin>/init.lua` or `lua/<plugin>.lua`), tests, and CI. Check relevant Makefile targets, `doc/<plugin>.txt`, tags, changelog, and lazy.nvim compatibility.

## First move

Before editing, list every proposed file and drop anything excluded or not strictly necessary. **Explicit exclusions override all defaults**, including updating vimdoc after adding a command. Inspect existing tests and CI before adding infrastructure.

## Workflow

**Config:** Follow `references/neovim-config.md`. Prove which config is loaded before trusting a repro, and validate UI symptoms in a real TTY.

**Plugin:** Use `references/plugin-structure.md` for patterns and templates. Apply only the requested steps:

1. **Structure:** For new plugins scaffold `lua/<name>/init.lua`, optional `plugin/` autoload, `doc/`, and `Makefile`. Prefer one `lua/<plugin>/<feature>.lua` per feature and only the necessary `require` or registration in existing files.
2. **Setup:** Provide defaults for every option on `M.config`, merge user opts with `vim.tbl_deep_extend("force", ...)`, and make `setup()` idempotent.
3. **Registration:** Use `vim.api.nvim_create_user_command` and `vim.keymap.set`, not `vim.cmd` strings. Consider `vim.api.nvim_create_autocmd` vs `vim.cmd("autocmd ...")`, `vim.treesitter`, and lazy.nvim loading hints only when relevant.
4. **Tests:** Cover feature behavior, not internals, in plenary.nvim `tests/*_spec.lua`. Use `tests/minimal_init.lua`, never the user's full config.
5. **CI:** In `.github/workflows/`, explicitly install every tool on a fresh runner: Neovim `stable` and `nightly` (e.g. `rhysd/action-setup-vim`), selene, and stylua (dedicated action or `cargo install stylua`). `actions/checkout` rejects any `path` outside the workspace, so check out the plugin with `path: repo` and `nvim-lua/plenary.nvim` with `path: plenary.nvim`, then run `make test` with `working-directory: repo`. The bootstrap then finds plenary at `../plenary.nvim`, as it does locally.
6. **Docs and release:** Maintain `doc/<plugin>.txt` vimdoc; optionally generate HTML or convert Markdown via panvimdoc/lemmy-help. Tag `v*` releases via GitHub Actions. Keep `lua/` and `doc/` at repo root for lazy.nvim.

## Guardrails

- Never restructure unrelated modules, workflows, or docs. For CI, lint, or bootstrap-only requests, limit edits to `.github/workflows/`, `Makefile` lint/test targets, and `tests/minimal_init.lua` or equivalent. Never edit `lua/<plugin>/`; ask if a test hook is missing.
- “Do not vendor” forbids committed dependency source and submodules, **not** ephemeral `actions/checkout` or `git clone` job steps. A fresh runner still needs the plenary checkout.

## Validation

- Run `make lint` (selene + stylua) and `make test` (plenary). For CI-only changes, verify tool installation, checkout/runtimepath agreement, and no committed dependencies; local caches can mask missing steps.
- In Neovim, run `:lua require("<plugin>").setup()` repeatedly without errors and confirm `:help <plugin>` renders correctly.

## Examples

- “Why does lazy.nvim load the wrong version?” → config path.
- “Add `:Glimpse` and `<leader>gp` with plenary tests.” → minimal feature and registration.
- “Set up lint and tests on stable and nightly.” → CI only.

## Reference files

- `references/neovim-config.md` — config targeting, isolation, `vim.pack`, Blink, Copilot, LSP, and API edge cases.
- `references/plugin-structure.md` — plugin layout, setup, plenary tests, CI workflows, vimdoc, and release templates.
