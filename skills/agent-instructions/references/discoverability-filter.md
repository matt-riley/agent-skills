# Applying the discoverability filter

The filter's three questions are in [SKILL.md](../SKILL.md#discoverability-filter). This file covers the hard cases.

## What an agent can discover

It reads the README, docs, config (`tsconfig.json`, `package.json`, workflows, Terraform or Go modules), scripts, nearby source and comments, the directory tree and similar code. It cannot find:

- undocumented conventions, institutional policy or security gates
- deployment, signing or approval procedures that live outside the repo
- lessons from past mistakes, or version-specific traps it has not hit yet

## Partly discoverable lines

- **The rule is enforced, but how to satisfy it is not shown.** Keep the how. `noImplicitAny` is in `tsconfig.json`; "use `unknown` at boundaries and narrow with guards" is not.
- **The pattern is visible in code.** Keep it only when it is new, inconsistently applied or easy to miss. If every handler already follows it, drop it.
- **The tool choice is visible, but the reason is not.** Keep a real constraint, such as "Bun, because the deploy image has no Node". Drop a preference.

## Checking accuracy

Confirm that paths exist and commands run as written, that tool behavior has not changed in a recent update, and that learned rules were validated rather than guessed. If unsure, test it; if wrong, fix or delete it.

## Judging impact

Keep lines that prevent a class of mistakes or a wasted review cycle. Delete nice-to-know lines.

Include a line that might be discoverable when missing it is costly: security and signing gates, approval or deployment steps, version-specific behavior, and mistakes that agents have repeated across sessions.

## Rewriting weak lines

| Weak line | Problem | Rewrite or action |
| --- | --- | --- |
| "`src/` contains application code, `tests/` contains tests." | The tree shows it | Delete. Put a non-obvious layout in the README |
| "Use oxfmt and oxlint. CI fails otherwise." | Scripts and CI show it | Delete, or state the constraint that rules out the usual alternative |
| "To add an endpoint, create a file in `routes/`, export it and import it." | Tutorial | "Routes are not auto-discovered: import each new handler in `index.ts`." |
| "Write clean code and comment complex logic." | Generic | "Recursive algorithms need a comment with the base case and recurrence; see `sorting.go`." |
| "Quality matters, so review your changes." | Motivational | "Before committing, run `npm run test && npm run lint`." |
