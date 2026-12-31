# Neovim plugin structure, tests, CI, and docs

## Plugin structure

```
<plugin>.nvim/
├── lua/
│   └── <plugin>/
│       ├── init.lua          # entry point: setup(), module table
│       ├── config.lua        # default configuration
│       └── <feature>.lua     # one module per feature
├── plugin/
│   └── <plugin>.lua          # autoload: calls require("<plugin>").setup()
├── doc/
│   ├── <plugin>.txt          # vimdoc help file
│   └── <plugin>.html         # rendered HTML (optional)
├── tests/
│   └── <plugin>/
│       └── <feature>_spec.lua
├── .github/
│   └── workflows/
│       ├── lint.yml
│       └── test.yml
├── .stylua.toml
├── selene.toml
├── Makefile
└── README.md
```

## Setup and registration

```lua
-- lua/<plugin>/init.lua
local M = {}

M.config = {
    enabled = true,
    keymaps = { run = "<leader>mc" },
    highlights = { header = "Comment" },
}

function M.setup(opts)
    M.config = vim.tbl_deep_extend("force", M.config, opts or {})
    if not M.config.enabled then
        return
    end

    vim.api.nvim_set_hl(0, "MyPluginHeader", { link = M.config.highlights.header })

    vim.api.nvim_create_user_command("MyCommand", function()
        require("<plugin>.feature").run()
    end, {})

    vim.keymap.set("n", M.config.keymaps.run, function()
        require("<plugin>.feature").run()
    end, { desc = "My command" })
end

return M
```

- `vim.tbl_deep_extend("force", ...)` keeps an explicit `false` and ignores absent keys.
- Repeated `setup()` calls must not duplicate registrations. Create autocommands in a group from `nvim_create_augroup(name, { clear = true })`.

## Testing with plenary.nvim

```lua
-- tests/<plugin>/feature_spec.lua
local feature = require("<plugin>.feature")

describe("feature", function()
    before_each(function()
        require("<plugin>").setup({ enabled = true })
    end)

    it("returns the expected value", function()
        local result = feature.do_something()
        assert.are.same("expected", result)
    end)
end)
```

Use `make test` to run:

```makefile
test:
	nvim --headless --noplugin -u tests/minimal_init.lua -c "PlenaryBustedDirectory tests/ { minimal_init = 'tests/minimal_init.lua' }"
```

Two easily missed details:

- `PlenaryBustedDirectory` quits and exits non-zero when a spec fails. A bare
  `test_directory()` call returns a boolean to Lua and leaves the editor
  running, so a `make test` built on it hangs forever. Note that `nvim -c`
  still exits 0 when a `-c` command errors, so a broken bootstrap can look green.
- Plenary's command only exists once its plugin file is sourced, which is why
  the bootstrap below calls `runtime! plugin/plenary.vim`.

The `minimal_init.lua` bootstraps plenary and the plugin without loading the user's full config:

```lua
-- tests/minimal_init.lua
vim.opt.runtimepath:prepend(vim.fn.getcwd())
vim.cmd([[set runtimepath+=../plenary.nvim]])
vim.cmd([[runtime! plugin/plenary.vim]])
```

- Reset plugin state in `before_each` so specs do not depend on order.
- Test error paths with `pcall`.

## CI with GitHub Actions

**Lint workflow (`.github/workflows/lint.yml`):**

```yaml
name: Lint
on: [push, pull_request]
jobs:
  selene:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: NTBBloodbath/selene-action@v1
        with:
          token: ${{ secrets.GITHUB_TOKEN }}
  stylua:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: JohnnyMorganz/stylua-action@v4
        with:
          token: ${{ secrets.GITHUB_TOKEN }}
          version: latest
          args: --check .
```

**Test workflow (`.github/workflows/test.yml`):**

```yaml
name: Test
on: [push, pull_request]
jobs:
  test:
    strategy:
      matrix:
        os: [ubuntu-latest]
        nvim-version: [stable, nightly]
    runs-on: ${{ matrix.os }}
    steps:
      # Two sibling folders inside the workspace: actions/checkout fails on a
      # path outside it, such as `../plenary.nvim`.
      - uses: actions/checkout@v4
        with:
          path: repo
      - uses: rhysd/action-setup-vim@v1
        with:
          neovim: true
          version: ${{ matrix.nvim-version }}
      - uses: actions/checkout@v4
        with:
          repository: nvim-lua/plenary.nvim
          path: plenary.nvim
      # From `repo`, minimal_init.lua finds plenary at `../plenary.nvim`.
      - run: make test
        working-directory: repo
      - uses: peaceiris/actions-gh-pages@v4
        if: github.ref == 'refs/heads/main' && matrix.nvim-version == 'stable'
        with:
          github_token: ${{ secrets.GITHUB_TOKEN }}
          publish_dir: ./repo/doc
```

## Documentation

```
*<plugin>.txt*   My Neovim Plugin

==============================================================================
CONTENTS                                            *<plugin>-contents*

  1. Introduction ....................... |<plugin>-intro|
  2. Commands ........................... |<plugin>-commands|
  3. Configuration ...................... |<plugin>-config|

==============================================================================
INTRODUCTION                                         *<plugin>-intro*

<plugin>.nvim does something useful.

==============================================================================
COMMANDS                                             *<plugin>-commands*

:MyCommand                                           *:MyCommand*
    Runs the main feature.

==============================================================================
CONFIGURATION                                        *<plugin>-config*

>lua
    require("<plugin>").setup({
        enabled = true,
        keymaps = {
            toggle = "<leader>tt",
        },
    })
<
```

Generate HTML from the vimdoc with a Makefile target:

```makefile
doc:
	nvim --headless -c "lua require('<plugin>.docgen').generate()" -c "qa!"
```

Or use `panvimdoc` or `lemmy-help` for markdown-to-vimdoc conversion.

## Release automation

```yaml
# .github/workflows/release.yml
name: Release
on:
  push:
    tags:
      - "v*"
jobs:
  release:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: softprops/action-gh-release@v2
        with:
          generate_release_notes: true
```

lazy.nvim needs only `lua/` and `doc/` at the repository root; no packaging step.
