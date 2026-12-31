---
name: templ-templates
description: "Edit and troubleshoot server-side HTML templates (.templ files for Go's templ framework), including regeneration and handler wiring. Use when changing UI components, layouts, or page templates."
license: GNU GPL v3
metadata:
  version: 1.3.2 # x-release-please-version
  owner: mattriley
  category: frontend
  audience: general-coding-agent
  maturity: stable
  kind: task
---

# Templ templates

## Use this skill when

Edit Go `.templ` components or layouts, regenerate stale `*_templ.go` symbols, or change handler-to-template data flow.

## Do not use this skill when

Only CSS or assets change. Use `code-generation` for broader schema or query generation.

## Inputs to gather

Identify the target template, consuming handlers, typed parameters, and repo generation target.

## First move

Look alongside handlers or under `internal/`, `templates/`, or `web/`:

```bash
find . -name "*.templ" -not -path "*/vendor/*"
```

## Workflow

1. Edit markup and parameter use in `.templ`. Compute values in the handler or domain layer.
2. Regenerate after every change with `templ generate`, `make templ-generate`, or `make generate` per repo convention. Regenerate first for missing `*_templ.go` symbols.
3. Call the generated render function with typed data. Set `Content-Type: text/html; charset=utf-8` before rendering HTML.

## Guardrails

Never hand-edit `*_templ.go`. Regeneration overwrites it. If output stays stale, rebuild: Go doesn't detect `.templ` changes automatically.

## Validation

Inspect the generated Go diff for unintended changes. Run `go build ./...` or the repo's narrow build target before the test suite. Report build and test results for the affected handlers or pages.

## Reference files

- Read `references/examples.md` when you need concrete user utterances, expected behaviour, or a model answer shape to mirror.
- Read `references/edge-cases.md` when the request is a near miss, partially matches this skill, or the first attempt fails.
