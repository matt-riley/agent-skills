---
name: modern-web-guidance
description: "Modern web platform API guidance for avoiding legacy HTML, CSS, and JavaScript patterns. Use when implementing web interfaces, forms, accessibility, performance, browser APIs, or animations."
license: GNU GPL v3
metadata:
  version: 2.0.1 # x-release-please-version
  category: workflow
  audience: general-coding-agent
  maturity: draft
  kind: reference
---

# Modern Web Guidance

## Use this skill when

Choose modern HTML, CSS, JavaScript, or browser APIs for UI, forms, accessibility, performance, animations, or security, including framework adaptations.

## Do not use this skill when

- Backend, CI/CD, infrastructure, or tooling configuration is the main task.
- Runtime errors → `systematic-debugging`; dead CSS/JS audits → `fallow`.
- Existing UI polish → [`make-interfaces-feel-better`](../make-interfaces-feel-better/SKILL.md); TypeScript API contracts → `schema-boundary-typing`.

## Inputs to gather

Identify the platform decision, framework, and browser support policy.

## First move

Before implementing, check the matching static reference below for a modern pattern. For uncovered topics such as UX animations, scroll effects, passkeys, security, privacy, Chrome built-in AI, or WebMCP, search the full guide library.

## Workflow

Search by action, then retrieve the matching guide. If similarity is low, browse with `list`.

```sh
npx -y modern-web-guidance@latest search "<query>"
# Returns: [{ id, description, category, featuresUsed, tokenCount, similarity }]
npx -y modern-web-guidance@latest retrieve "<id>"
npx -y modern-web-guidance@latest list
```

Requires Node.js ≥ 20 (`npx.cmd` on Windows). After first install, TensorFlow.js searches locally offline without API keys.

Adapt the pattern to the framework (React hooks, Vue composables, Angular directives, Svelte) rather than pasting guide code into JSX/SFC templates. Flag support and polyfill risks.

## Guardrails

- Project policy (e.g. Safari 17.4+, no polyfills) overrides guide defaults. Otherwise prefer **Baseline Widely Available** without fallbacks; follow guide fallbacks for *Newly Available* or *Limited Availability* features.
- Suggest documenting policy in `AGENTS.md` for restricted runtimes (Electron, Tauri), excluded browsers, or polyfill concerns.
- For validation UX use `:user-invalid`/`:user-valid`, never `:invalid`/`:valid`.
- For visually hidden content use `clip-path: inset(50%)` from `references/accessibility.md`, not `position: absolute; clip: rect(0,0,0,0)`.
- Manage the cascade with `@layer` + `:where()`; don't assume BEM is required.

## Validation

Run project lint, tests, and browser checks for code changes. Check trigger coverage for system dark mode, accessible light-dismiss dialogs, LCP, autofill, and scroll progress; exclude GitHub Actions, compiler errors, and Terraform.

## Examples

**Branded `<select>`:** see `references/css.md` (form controls and browser UI) for `appearance: base-select` + `::picker(select)`.

**Dialog entry/exit and passkey registration:**

```sh
npx -y modern-web-guidance@latest search "animate dialog open close"
# → id: "animate-to-from-top-layer"
npx -y modern-web-guidance@latest retrieve "animate-to-from-top-layer"
npx -y modern-web-guidance@latest search "passkey registration"
# → id: "passkey-registration"
npx -y modern-web-guidance@latest retrieve "passkey-registration"
```

## Reference files

- `references/css.md` — cascade, dark mode, container queries, `:has()`, anchor positioning, transitions, reduced motion.
- `references/html.md` — semantics, `fetchpriority`, native dialogs/popovers, `inert`, media.
- `references/accessibility.md` — WCAG 2.2, ARIA, `.visually-hidden`, keyboard navigation, live regions, focus management.
- `references/performance.md` — LCP/INP/CLS, `content-visibility`, images, service workers (Workbox), code splitting.
- `references/forms.md` — autofill, validation timing, branded controls, payment/sign-in/address forms, security.
- [`PROVENANCE.md`](PROVENANCE.md) — authorship and changelog. Static guides from GoogleChrome/modern-web-guidance v0.0.169 (Apache-2.0); the CSS reference combines styling and layout.
