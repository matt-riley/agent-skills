---
name: astro-seo
description: "Audit and improve SEO for Astro sites, including metadata, structured data, sitemaps, indexing, Open Graph images, schema endpoints, and related search visibility setup."
license: GNU GPL v3
metadata:
  version: 1.3.2 # x-release-please-version
  category: frontend
  audience: general-coding-agent
  maturity: stable
  kind: task
---

# Astro SEO

## Use this skill when

Audit or implement technical SEO, indexing or agent-discovery features on an Astro site.

## Do not use this skill when

Skip non-Astro sites and content strategy without implementation. For copy alone, use [`writing-and-editing`](../writing-and-editing/SKILL.md): metadata-audit for short strings, readability-audit for longer prose.

## Inputs to gather

Check deployment target, `package.json` scripts and Astro version, `src/content`, `src/pages`, layouts, head components, SEO helpers and existing CI checks.

## First move

Confirm Astro and read `astro.config.*` (adapter, integrations, i18n and `site`) before proposing changes. **Missing or local-only `site` blocks canonical, sitemap and Open Graph URL work.** Verify the production origin and check whether `@jdevalk/astro-seo-graph` is installed or needs upgrading.

## Workflow

1. Trace existing output to files and routes. Audit:
   - Head metadata, self-canonicals for paginated and localized pages, and `hreflang` alternates for declared locales.
   - Collection validation, structured data and JSON-LD from actual frontmatter, absolute OG image URLs and Twitter cards.
   - Sitemaps, robots, RSS alternates, indexing, IndexNow, redirects, performance, broken links and build-time validation.
   - Agent discovery: schema endpoints and maps, `llms.txt`, NLWeb and markdown alternates.
2. Preserve working custom code. Prefer `@jdevalk/astro-seo-graph` when it materially simplifies missing head, schema, IndexNow, redirect or validation features. Install if absent, upgrade if outdated or selectively wire existing features.
3. Implement only the gaps. Run `writing-and-editing` in metadata-audit mode on generated or revised titles, descriptions, FAQ answers and excerpts. Suggest readability-audit as a follow-up for new long-form prose.

## Outputs

Quote relevant config or code, identify affected routes and report recommended or applied changes with generated-output evidence. Flag manual Search Console, Bing Webmaster Tools, analytics or IndexNow key setup.

## Guardrails

Don't add SSR or client hydration for output Astro can emit statically. Check host-specific redirects and headers only when relevant.

## Validation

Run existing project checks first (`astro check` and/or `npm run build`). Inspect representative HTML for canonicals and metadata; verify affected sitemap, robots, RSS, schema, OG and discovery routes or files. Surface SEO warnings even if the build passes.

## Examples

- Audit an Astro blog's metadata and indexing.
- Add structured data, OG images, schema endpoints or `llms.txt` to an existing site.

## Reference files

- Read `references/implementation-recipes.md` when you need implementation recipes for installing, upgrading, and wiring the recommended Astro SEO stack.
