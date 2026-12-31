# Reverse prompt brief template

```md
Goal:
- <what should happen>

Constraints:
- <behavioral, file, tooling, or rollout constraints>

Deliverables:
- <what the agent should produce>

Approval rule:
- <what must be true before the work is considered complete>

Exact files or directories:
- <@file or @dir references when known>

Assumptions:
- <safe assumptions the agent is making>

Validation or checks:
- <commands, tests, review gates, or other completion checks when known>

Recommended next phase:
- <research | plan | implement>
```

- Use exact `@` file or directory references when grounded. If unknown but not blocking, say so instead of inventing them.
- For explicit success criteria or a definition of done, make every approval rule and check testable, and include the failure checks. Say which conditions cannot be verified yet.
- Keep blockers outside the brief.

## Example

Request: `Improve this prompt: audit @skills/README.md`

```md
Goal:
- Audit `@skills/README.md` for unclear or overlapping routing

Constraints:
- Report only; do not edit files

Deliverables:
- Findings with the affected entry and a suggested fix

Approval rule:
- Every finding cites an entry in the file

Exact files or directories:
- `@skills/README.md`

Assumptions:
- "Audit" means routing clarity, not prose style

Validation or checks:
- Compare each finding with the named skill's `SKILL.md`

Recommended next phase:
- research
```
