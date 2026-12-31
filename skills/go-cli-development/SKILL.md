---
name: go-cli-development
description: "Develop, structure, and release Go CLI tools. Use when building a new Go CLI, adding subcommands or flags, wiring config, formatting output, setting up goreleaser + Homebrew distribution, or debugging CLI-specific behavior — not for build failures or test debugging."
license: GNU GPL v3
metadata:
  version: 2.0.1 # x-release-please-version
  category: go
  audience: general-coding-agent
  maturity: stable
  kind: task
---

# Go CLI development

## Use this skill when

Build or extend a Go CLI: commands, arguments, flags, config, tables or JSON, TUIs, terminal cleanup, shutdown, version injection and multi-platform GoReleaser/Homebrew distribution.

## Do not use this skill when

- Build, GOROOT, CI parity, test logic or coverage fails: [`testing-workflows`](../testing-workflows/SKILL.md).
- Only error design or `func(string) error` compatibility matters: [`go-error-patterns`](../go-error-patterns/SKILL.md).
- The user asks for pre-edit discovery only: [`context-map`](../context-map/SKILL.md).
- The release pipeline itself fails: [`goreleaser-release-pipeline`](../goreleaser-release-pipeline/SKILL.md).

## Inputs to gather

CLI name, module path, command tree, existing framework, target platforms and whether GoReleaser or a Homebrew tap is expected.

## First move

Trace `main.go` through `cmd/` to the affected command, flag or config. For a new CLI, start with the layout below. Inspect existing version injection, `.goreleaser.yaml` and tap formulas before adding release wiring.

## Workflow

### 1. Project structure

```
<cli-name>/
├── main.go              # entrypoint: calls cmd.Execute()
├── cmd/
│   └── <name>/
│       ├── root.go      # root command, persistent flags, version
│       └── <subcmd>.go  # one file per subcommand
├── internal/
│   ├── config/          # viper + env wiring
│   └── <domain>/        # domain logic, kept separate from cmd
└── .goreleaser.yaml     # release config (when ready)
```

Keep `main.go` to the import and `cli.Execute()` call. Start with stdlib `flag` for 1–3 simple commands. Follow existing Cobra conventions; deep trees or `PreRunE` hooks may justify introducing it.

### 2. Version injection

Inject version, commit, and date at build time with `-ldflags`:

```go
// cmd/cli/root.go
var (
    version = "dev"
    commit  = "none"
    date    = "unknown"
)

func init() {
    rootCmd.Version = fmt.Sprintf("%s (commit %s, built %s)", version, commit, date)
}
```

In `.goreleaser.yaml`, wire the ldflags:

```yaml
builds:
  - ldflags:
      - -s -w
      - -X github.com/owner/repo/cmd/cli.version={{.Version}}
      - -X github.com/owner/repo/cmd/cli.commit={{.Commit}}
      - -X github.com/owner/repo/cmd/cli.date={{.Date}}
```

For local builds without goreleaser, use a `Makefile` target or `go build -ldflags "-X ..."`.

### 3. Config wiring

Wire config with viper when the CLI reads config files, env vars, or both:

```go
// internal/config/config.go
func Init() (*Config, error) {
    v := viper.New()
    v.SetConfigName("config")
    v.SetConfigType("yaml")
    v.AddConfigPath("$HOME/.config/<cli>/")
    v.AddConfigPath(".")
    v.AutomaticEnv()
    v.SetEnvPrefix("CLI")
    v.SetEnvKeyReplacer(strings.NewReplacer(".", "_"))

    if err := v.ReadInConfig(); err != nil {
        if _, ok := err.(viper.ConfigFileNotFoundError); !ok {
            return nil, err
        }
    }

    var cfg Config
    if err := v.Unmarshal(&cfg); err != nil {
        return nil, err
    }
    return &cfg, nil
}
```

Prefer `~/.config/<cli>/` and the `<CLI>_` env prefix. Resolve home with `os.UserHomeDir()` or Viper's `$HOME` expansion.

### 4. Output formatting

- Tables: `github.com/jedib0t/go-pretty/v6/table` or `github.com/olekukoneko/tablewriter`.
- Color: `github.com/fatih/color` only for terminals (check `os.Stdout` with `term.IsTerminal`).
- Long operations: `github.com/schollz/progressbar/v3`.
- Structured data: `--json` / `--output json` with `encoding/json` and a dedicated output struct.

### 5. Signal handling and graceful shutdown

Wire OS signal handling for any CLI that runs a long-lived process:

```go
func run(ctx context.Context) error {
    ctx, cancel := signal.NotifyContext(ctx, os.Interrupt, syscall.SIGTERM)
    defer cancel()
    // ... long-running work, checking ctx.Err()
    return nil
}
```

For Bubble Tea TUIs, the framework handles signals; do not add a second signal handler.

### 6. Goreleaser and Homebrew distribution

- Set `CGO_ENABLED=0` for static distribution binaries (scratch or minimal Linux).
- Include `darwin` and `linux` in `goos`; add `windows` only on request. Normalize Go arch names with `archives.name_template`.
- Supply `HOMEBREW_TAP_GITHUB_TOKEN` in CI. Leave tap owner, repository, commit author and contact email as placeholders until supplied by the release owner.

### 7. Testing CLI behavior

Capture stdout/stderr with `cmd.SetOut` and `cmd.SetErr`. Test one behavior per case (help, flag parsing, invalid-input errors), not Cobra wiring.

```go
func TestRootCmd_HelpFlag(t *testing.T) {
    cmd := NewRootCmd()
    cmd.SetArgs([]string{"--help"})
    var buf bytes.Buffer
    cmd.SetOut(&buf)
    err := cmd.Execute()
    require.NoError(t, err)
    assert.Contains(t, buf.String(), "Usage:")
}
```

## Outputs

Deliver the requested command/config changes and CLI integration tests, plus versioned release and tap wiring when in scope.

## Guardrails

- Ask before introducing Cobra. Add Bubble Tea or other Charmbracelet TUI libraries only for explicit TUI requests.
- Never hard-code home paths or pull in a large framework just for color.

## Validation

Run `go build ./...` and `go test ./...` from the repo root. Check `<binary> --version` for version, commit and date. With GoReleaser, run `goreleaser check`; skip `goreleaser release --snapshot` unless asked.

## Examples

- "Add a `list` subcommand with table and `--format json` output."
- "Read YAML from `~/.config/<cli>/` or `--config` with Viper."
- "Release darwin/amd64, darwin/arm64 and linux/amd64 binaries with a Homebrew formula."

## Reference files

- [`references/cli-framework-choice.md`](references/cli-framework-choice.md) — `flag` vs Cobra and layout conventions.
- [`references/goreleaser-homebrew.md`](references/goreleaser-homebrew.md) — full release config, tap setup, CI token and checklist.
