---
name: github-presence
description: "Audit and improve GitHub profile, organization, and repository presentation. Use for profile READMEs, pinned repositories, README quality, community health files, templates, and repo metadata."
license: GNU GPL v3
metadata:
  version: 1.3.2 # x-release-please-version
  owner: mattriley
  category: writing
  audience: general-coding-agent
  maturity: stable
  kind: task
---

# GitHub presence

## Use this skill when

Audit or improve a GitHub profile, organization or repository for clarity, trust and conversion, including coordinated changes across profiles and repos.

## Do not use this skill when

- Only prose or metadata wording needs polish: [`writing-and-editing`](../writing-and-editing/SKILL.md).
- An Actions run failed: [`github-actions-failure-triage`](../github-actions-failure-triage/SKILL.md).
- The task is account administration (permissions, billing) or open-source strategy without a specific public surface.

## Inputs to gather

Target, audience, goal, strongest projects and public proof points, review-only vs file changes, and available `gh` access or checkout.

## First move

Identify which files belong to the profile, repository or org defaults. Audit the live presentation before generating anything.

## Workflow

- **Profile:** Distinguish personal from organization profiles. Check README, bio, links, widgets and pins. Recommend exact text and projects to feature; flag weak pinned repos for separate cleanup.
- **Repository:** Compare README and metadata with actual stack, CI, releases and publishing. Check community health files, issue/PR templates and public `.github` automation.
- **Org defaults:** Locate the organization's `.github` repo. Put shared health files, templates and the org profile there rather than in a single project's local files.

Rank gaps by visibility and impact on the audience. For a dedicated pass on bios, descriptions, taglines or README copy, use `writing-and-editing` after the audit.

## Outputs

Prioritized findings, requested file changes with exact paths, and explicit manual settings changes such as bio text, repo metadata or pins.

## Guardrails

Respect review-only scope. Fix only material gaps for this project's audience, stack and maturity; don't generate a generic bundle or conflate org defaults with local overrides.

## Validation

Verify target locations, usernames, README links, badge and widget URLs, and template paths.

## Reference files

- `references/profile-surface.md` — personal and organization profiles.
- `references/repository-surface.md` — repo README, metadata, health files and templates.
- `references/generation-recipes.md` — file-generation recipes.
