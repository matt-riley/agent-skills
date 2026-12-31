# Write the PRD

Synthesize from the conversation and repository before asking anything. Ask only about gaps that would change scope, user stories, or destination, and don't hold up the rest of the draft for them.

1. Read the conversation and the affected code, ADRs, and nearby tests. Note the domain terms, the modules or surfaces likely to change, and existing test patterns.
2. Fill [the template](../assets/to-prd-prd-template.md) in order, using the repository's vocabulary:
   - **Problem Statement, Solution:** the user's perspective, not implementation.
   - **User Stories:** cover primary flows, edge cases, operator or admin roles, permissions, failure, and recovery where they matter.
   - **Implementation Decisions:** responsibilities, interfaces, contracts, schema or API effects, and architecture, based on current code. Prefer deep, stable module boundaries. No file paths or code snippets.
   - **Testing Decisions:** external behaviour, surfaces to test, and the closest existing tests. No file paths or code snippets.
   - **Out of Scope:** explicit enough to prevent scope creep.
   - **Further Notes:** open questions, dependencies, and rollout. State blockers plainly; never write an uncertainty as fact.
3. If publication was requested, use the project's verified issue conventions. Otherwise, or if labels, templates, or permissions cannot be verified, return the complete markdown and name any blocker. Never invent labels such as `needs-triage`.

If the code is too poorly understood to describe the work, switch to [`acquire-codebase-knowledge`](../../acquire-codebase-knowledge/SKILL.md). For multi-round collaboration with reader feedback, use [`writing-and-editing`](../../writing-and-editing/SKILL.md).
