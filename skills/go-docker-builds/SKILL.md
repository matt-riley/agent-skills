---
name: go-docker-builds
description: "Containerize Go services with production-ready multi-stage Docker builds. Use when writing or debugging a Dockerfile for a Go service, setting up static compilation for scratch/distroless images, adding health checks, or wiring image builds into CI — not for Docker Compose local dev stacks or non-Go Dockerfiles."
license: GNU GPL v3
metadata:
  version: 1.1.1 # x-release-please-version
  category: go
  audience: general-coding-agent
  maturity: stable
  kind: task
---

# Go Docker builds

## Use this skill when

Build or debug production Go images: Dockerfile stages, compilation or linking, CGO, minimal runtimes, health checks, signals, graceful shutdown, multi-platform builds or CI registry pushes.

## Do not use this skill when

- The Dockerfile isn't for Go. For local `docker compose up` stacks use [`docker-compose-dev`](../docker-compose-dev/SKILL.md).
- `go build` fails outside Docker: [`testing-workflows`](../testing-workflows/SKILL.md).
- The issue is the Actions workflow, not image construction: [`github-actions-failure-triage`](../github-actions-failure-triage/SKILL.md).

## Inputs to gather

Module, Go version and binary entry point (`go.mod`, `main.go`), Dockerfile, `.dockerignore`, CI workflow, registry/image and target platforms.

## First move

Check `import "C"`, `CGO_ENABLED` and native dependencies before choosing the final stage: `scratch` for static Go, Alpine for dynamic musl or packaged runtime data, distroless for hardening. Check CA and timezone needs.

## Workflow

### 1. Static build

```dockerfile
FROM golang:1.26-alpine AS builder

WORKDIR /app
COPY go.mod go.sum ./
RUN go mod download
COPY . .

RUN CGO_ENABLED=0 go build -ldflags="-s -w" -o /app/server ./cmd/server

FROM scratch

COPY --from=builder /app/server /server
COPY --from=builder /etc/ssl/certs/ca-certificates.crt /etc/ssl/certs/

EXPOSE 8080
ENTRYPOINT ["/server"]
```

Cache `go mod download` before `COPY . .` so source edits reuse dependencies. Strip debug info with `-ldflags="-s -w"`.

### 2. CGO builds

For CGO (e.g. `go-sqlite3`), add `gcc` and `musl-dev` to the builder and enable CGO:

```dockerfile
FROM golang:1.26-alpine AS builder

RUN apk add --no-cache gcc musl-dev

WORKDIR /app
COPY go.mod go.sum ./
RUN go mod download
COPY . .

RUN CGO_ENABLED=1 go build -ldflags="-s -w" -o /app/server ./cmd/server
```

### 3. Non-root runtime

Dynamically linked musl binaries need Alpine rather than `scratch`. Include `tzdata` for timezone-aware services.

```dockerfile
FROM alpine:3.21

RUN apk add --no-cache ca-certificates tzdata
RUN addgroup -S app && adduser -S app -G app

COPY --from=builder /app/server /server

USER app
EXPOSE 8080
ENTRYPOINT ["/server"]
```

For `scratch` images, copy `/etc/passwd` from the builder or use a numeric UID:

```dockerfile
FROM scratch
COPY --from=builder /etc/passwd /etc/passwd
COPY --from=builder /etc/group /etc/group
COPY --from=builder /app/server /server
USER 1000:1000
EXPOSE 8080
ENTRYPOINT ["/server"]
```

### 4. Health checks

Probe `/health` via the binary or `wget` on Alpine. With a shell:

```dockerfile
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
    CMD /server health || exit 1
```

On shell-less `scratch`, use exec form `HEALTHCHECK CMD ["/server", "health"]`. The binary must implement `health` and exit 0 on success.

### 5. Multi-platform builds

```bash
docker buildx build \
    --platform linux/amd64,linux/arm64 \
    --tag ghcr.io/owner/repo:latest \
    --push .
```

In `.goreleaser.yaml`, multi-platform Docker builds are configured under `dockers`:

```yaml
dockers:
  - image_templates:
      - "ghcr.io/owner/repo:{{ .Tag }}"
      - "ghcr.io/owner/repo:latest"
    dockerfile: Dockerfile
    build_flag_templates:
      - "--platform=linux/amd64,linux/arm64"
```

### 6. CI integration (GitHub Actions)

For GHCR, grant `packages: write` to `GITHUB_TOKEN` (no PAT needed), cache layers and tag both the commit SHA and `latest`:

```yaml
jobs:
  docker:
    runs-on: ubuntu-latest
    permissions:
      contents: read
      packages: write
    steps:
      - uses: actions/checkout@v4
      - uses: docker/setup-buildx-action@v3
      - uses: docker/login-action@v3
        with:
          registry: ghcr.io
          username: ${{ github.actor }}
          password: ${{ secrets.GITHUB_TOKEN }}
      - uses: docker/build-push-action@v6
        with:
          context: .
          push: true
          tags: ghcr.io/${{ github.repository }}:${{ github.sha }},ghcr.io/${{ github.repository }}:latest
          cache-from: type=gha
          cache-to: type=gha,mode=max
```

### 7. .dockerignore

Always include a `.dockerignore` to keep the build context small:

```
.git
.github
*.md
.env
.env.*
tmp/
*.log
node_modules/
```

## Outputs

Provide a multi-stage Dockerfile, minimal `.dockerignore`, health probe or documented subcommand, and requested CI build/push wiring.

## Guardrails

- Pin the builder to the `go.mod` minor version (`go 1.26` → `golang:1.26-alpine`), never `:latest`.
- For `scratch`, require `CGO_ENABLED=0` and copy CA certificates for outbound HTTPS. It has no shell, package manager or built-in CA bundle.
- Prefer non-root execution. Keep secrets and unrelated files out of the build context.

## Validation

1. From the repo root, run `docker build -t test .` and `docker run --rm test`. Verify startup and the expected port.
2. Test the health endpoint or subcommand (`docker run --rm test health` with the `/server` entrypoint; `docker run --rm test /server health` without one).
3. For CI, confirm registry publishing on merge to main.

## Examples

- "Containerize this Go API on scratch with a health check."
- "Fix the Docker link failure for `go-sqlite3` with `CGO_ENABLED=0`."
- "Push the Go service image to GHCR on merges to main."

## Reference files

- [`references/health-check-patterns.md`](references/health-check-patterns.md) — scratch, Alpine and distroless probes.
