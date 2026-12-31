# Go build, toolchain, and CI parity

## Capture before editing

- The exact failing command, full output, and affected package or CI job. Note whether it fails locally, only in CI, or on one OS.
- The active toolchain and any overrides, compared with the version pinned in `go.mod` and CI:

```sh
go version
go env GOROOT GOTOOLDIR GOPATH GOVERSION
env | grep -E '^(GOROOT|GOTOOLDIR|GOPATH|GOTOOLCHAIN|GOFLAGS)='
```

Reproduce with the repo's Go command, or `go build` and `go test` on the affected packages, never a single file. Then decide: toolchain mismatch, CI parity or test isolation, or a package code defect. Rule out the first two before changing code.

## Toolchain mismatch

A correct `go version` does not rule out stale `GOROOT` or `GOTOOLDIR` exports. Unset any that point at an older install.

| Variable                | Check                                                                       |
| ----------------------- | --------------------------------------------------------------------------- |
| `GOROOT`                | Matches the active `go` binary; stale overrides survive toolchain upgrades  |
| `GOPATH`, `GOMODCACHE`  | Writable and owned by the right user                                        |
| `GOPROXY`               | Expected proxy, or `direct` for private modules; firewalls block downloads  |
| `GOPRIVATE`/`GONOSUMDB` | Cover private module hosts, or checksum lookups fail                        |
| `CGO_ENABLED`           | `0` for Lambda or static binaries, `1` if CGo is required                   |
| `GOOS`, `GOARCH`        | Match the target; a wrong-architecture build can still pass local tests     |

```sh
unset GOROOT GOTOOLDIR   # also remove the export from the shell profile
go clean -cache          # reset the build cache
go clean -modcache       # reset a corrupt module cache; forces re-download
go mod download && go mod verify
```

## `govulncheck` findings

1. Run `govulncheck -show=traces ./...`. A finding whose trace never reaches your code is advisory.
2. If every finding is in the standard library and fixed in a later Go patch, update the pinned toolchain (`go get go@<version>` or the `toolchain` directive in `go.mod`, plus CI pins). Do this before considering allowlists or workflow exceptions.
3. For Lambda or containers, check the runtime Go version as well as the build toolchain.

## Passes locally, fails in CI

- **OS and timing:** `t.TempDir()` cleanup races with goroutines or finished-event writes that outlive the test, often only on Linux. Wait for them before the test returns.
- **Fixtures:** tests may read only tracked files, never ignored paths or local dotfiles. Confirm with `git ls-files <path>`.
- **Modules:** `go mod tidy && git diff --exit-code go.mod go.sum`.
- **CGo:** CI often sets `CGO_ENABLED=0`, which breaks tests that need CGo.
- **Toolchain:** compare the CI job's `go env` with local output.

## Fix and confirm

Make the smallest fix in the affected package. Rerun the original failing command at package scope, and recheck `go version` and `go env` after changing pins or overrides. Never hand-edit generated files. Prefer the standard library, and ask before adding a dependency such as Cobra.
