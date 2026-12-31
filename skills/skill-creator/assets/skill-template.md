# Skill template

Copy `new-skill-starter/` for the files. This outline says what each section is for. Keep the order and omit any section that adds no signal.

| Heading | Contents |
| --- | --- |
| `## Use this skill when` | Requests and conditions that should activate it |
| `## Do not use this skill when` | Near misses, each with a link to the skill or surface that owns it |
| `## Inputs to gather` | What changes the approach, not everything available |
| `## First move` | The first concrete action |
| `## Workflow` | Ordered steps and decision points; for a `reference` skill, use navigation instead |
| `## Guardrails` | Constraints that prevent likely or costly mistakes |
| `## Validation` | Commands or evidence that prove success |
| `## Examples` | Two or three realistic requests |
| `## Reference files` | Each support file and when to read it |

## Eval files

Write the two files together; the starter shows the schemas.

- `evals/trigger-queries.json`: requests that should activate the skill, and near misses owned by the closest alternatives.
- `evals/evals.json`: `skill_name` plus cases with `id`, `prompt`, `expected_behavior`, and checkable `assertions`. `files` is optional. Cover representative tasks and routing boundaries.

Keep a case only if it would catch a real regression.
