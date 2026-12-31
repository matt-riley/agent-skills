# Skill selection guide

This guide helps you choose among the active skills in `skills/*`.
Start with the skill whose deliverable most directly matches the user's request, then add overlays only when they contribute distinct operational knowledge.

`skills/<name>/SKILL.md` remains the source of truth for any individual skill's workflow, boundaries, and support files.

## Core defaults

Start with these when the request matches them directly:

- `testing-workflows` — default test/debug loop for Go changes and unexpected failures
- `implementation-review` — review completed code or draft and harden a plan
- `security-basics` — cross-cutting auth, request-handling, and data-exposure guardrails
- `code-generation` — prerequisite overlay when generated output may be stale

For every completion claim, run the matching check on the final revision. Report the command, scope, result and gaps. Separate local evidence from hosted CI.

## Archived skills

One-shot migration skills live in `archived/`. They're still available but excluded from active discovery:

- `archived/aws-sdk-v2-to-v3-migration` — AWS SDK v2 to v3 migration
- `archived/circleci-to-github-actions-migration` — CircleCI to GitHub Actions migration
- `archived/mocha-to-jest-migration` — Mocha to Jest migration
- `archived/project-references-migration` — TypeScript Project References migration

## High-visibility operational guardrail

- `configuration-env` — keep this easy to find for startup failures, env drift, and deployment/config debugging, but do not force it into every task by default

## Local harness / personal environment

These skills depend on personal harness tooling and are **not portable to every agent environment**:

- `session-store-history` — cross-session recall via `session_store` (requires a read-only SQL tool and `session_store` access)
- `resolve-open-loops` — Lore `open_loop` / `assistant_goal` triage (requires Lore memory tools and the stabilisation-guard flow)

Load them only when the current harness exposes those tools; otherwise surface the limitation and use another evidence source.

## Families

### Governance and process

- `rpi-workflow` — full Research -> Plan -> Implement -> Validate discipline for non-trivial work
- `reverse-prompt` — sharpen a rough ask into a repository-grounded execution brief or contract-shaped brief before work starts
- `workflow-contracts` — define and enforce explicit entry/exit contracts for multi-step workflows
- `agent-instructions` — create or update AGENTS.md, copilot-instructions.md, and per-path instruction guides when agent guidance is stale or missing

### Writing and GitHub presence

- `writing-and-editing` — draft structured documents, audit prose readability, and review short metadata strings
- `github-presence` — improve GitHub profiles, org profile pages, repo presentation, and community-health surfaces

### TypeScript typing and config

- `tsc-error-triage` — root-cause-first triage for TypeScript compiler failures
- `tsconfig-hardening` — tighten or rationalize `tsconfig` safely and incrementally
- `schema-boundary-typing` — align runtime validation with truthful TypeScript boundary types
- `type-test-authoring` — add compile-time type regression tests for important APIs
- `typescript-any-eliminator` — systematically hunt and replace `any` types with precise inferred or explicit types

### JavaScript and TypeScript code health

- `knip` — find unused dependencies, exports, files, and unresolved imports with Knip in JS/TS projects
- `fallow` — audit JS/TS code health with the Fallow tool: dead code, duplication, circular dependencies, boundaries, and complexity

### CI and delivery workflows

- `github-actions-failure-triage` — diagnose failing runs from hosted logs or reproduce one job locally with `act` and Docker
- `github-actions-security-audit` — audit workflows against ten critical CI attack vectors, including unverified remote fetches and install scripts in secret-bearing release jobs
- `goreleaser-release-pipeline` — configure and operate a GoReleaser release pipeline with artifacts and changelogs
- `ci-images` — local CI parity and image-publishing workflows

### Testing, APIs, and delivery checks

- `http-api` — keep handler and OpenAPI spec in sync, and own HTTP integration tests for endpoints, auth, and request/response contracts
- `test-driven-development` — strict TDD discipline: failing test → minimal pass → refactor
- `systematic-debugging` — structured root-cause debugging when immediate fixes are elusive
- `api-smoke-validation` — post-deploy smoke tests that verify key API endpoints are alive and correct

### Go development

- `testing-workflows` — build, vet, and test Go packages with correct module and toolchain usage
- `go-cli-development` — develop, structure, and release Go CLI tools with cobra, goreleaser, and Homebrew
- `go-docker-builds` — containerize Go services with multi-stage Docker builds, scratch images, health checks, and CI
- `go-error-patterns` — apply idiomatic Go error wrapping, sentinel values, and `errors.As`/`errors.Is` patterns
- `aws-lambda-go-deployment` — package and deploy Go functions to AWS Lambda with the right runtime and IAM config

### Schema and persistence

- `database-migrations` — database migration workflow, including Cloudflare D1 via Wrangler with local/preview/remote promotion and recovery
- `cloudflare-d1-query-tuning` — Cloudflare D1 runtime query and repository-path tuning when schema or migration changes are out of scope
- `repository-adapters` — repository-layer adapter changes and DB error mapping

### Operations and runtime environment

- `docker-compose-dev` — local multi-service stack setup for prod-like development
- `observability-metrics` — `/health`, `/metrics`, and logging behavior validation

### Cloud and infrastructure

- `sam-cloudformation` — author, validate, and deploy SAM templates and CloudFormation stacks, including OIDC/AssumeRole deploy-auth denials
- `terraform-skill` — write, plan, apply, and troubleshoot Terraform configurations and state
- `secret-scan-triage` — identify, remediate, and prevent secret leaks caught by gitleaks

### Frontend and site quality

- `astro-seo` — Astro-specific SEO implementation and audit work
- `make-interfaces-feel-better` — UI polish for existing interfaces
- `templ-templates` — server-side templ template authoring and regeneration workflows

### Git and branch workflow

- `review-comment-resolution` — apply PR feedback, push the fix branch, and wait for resulting checks
- `git-worktrees` — set up isolated worktrees for parallel tasks, agents, or safer branch isolation, and configure or operate Worktrunk (`wt`) for hooks, LLM commits, merges, and parallel lanes
- `finishing-a-development-branch` — complete all finishing steps on a feature branch before opening a PR
- `github-cli-pr-workflow` — create, review, and merge pull requests using the GitHub CLI
- `git-signing-troubleshoot` — diagnose and fix commit/tag signing failures (GPG, SSH, 1Password)

### Research, knowledge, and discovery

- `acquire-codebase-knowledge` — deep-map an existing codebase into seven structured docs covering stack, architecture, conventions, integrations, testing, and concerns
- `autoresearch` — run an autonomous numeric-metric hill-climbing loop on an experiment branch, logging `results.tsv` and making keep/revert decisions
- `code-tour` — create or follow a guided tour through an unfamiliar codebase
- `context-map` — produce a domain-driven context map of bounded contexts and their integration relationships
- `code-intelligence` — use LSP for symbol navigation and text search for literal matches
- `graphify` — turn a mixed document or code corpus into a persistent knowledge graph and graph-oriented exports; use direct analysis skills when no graph artifact is needed (experimental; explicit invocation preferred)

### AI agent development

- `agent-governance` — implement safety, policy, trust scoring, and audit patterns for AI agents that call external tools
- `agent-supply-chain` — add integrity manifests and promotion gates to agent plugin and tool pipelines
- `agentic-eval` — design and run evaluation loops for agent outputs using reflection, evaluator-optimizer, or LLM-as-judge patterns

### Writing, docs, and planning artifacts

- `to-issues` — synthesize a PRD when framing is missing, then convert a conversation, PRD, or plan into well-formed GitHub issues
- `skill-creator` — create, upgrade, and standardise reusable skills with frontmatter, layering guidance, evals, and validation

### Developer experience and tooling

- `neovim` — configure a Neovim setup (plugins, keymaps, LSP wiring) and develop, test, and release Neovim Lua plugins
- `grill-me` — interrogate a plan or design; when the user explicitly mentions CONTEXT.md, ADRs, or a domain glossary, use its documentation mode
- `ast-grep` — run structural code search and rewrite using ast-grep patterns
- `modern-web-guidance` — apply current web platform guidance for a specific framework or API decision

## Selection rules

- Prefer the sharpest direct match over a generic process wrapper.
- Prefer the skill whose `Use this skill when` most directly matches the requested deliverable.
- If a skill's `Do not use this skill when` would apply, do not load it just because adjacent concepts appear.
- Use `rpi-workflow` when the task is genuinely multi-phase and execution discipline matters, not as the first answer to every non-trivial request.
- Use `writing-and-editing` when the main work is writing quality; use `github-presence` when the task is broader GitHub-surface setup or audit.
- Keep specialist skills when they preserve unique operational traps, recovery knowledge, or repo-contract checks.
- Treat `code-generation` as a prerequisite overlay unless regeneration itself is the main task.
