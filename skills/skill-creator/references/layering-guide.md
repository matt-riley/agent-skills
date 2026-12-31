# Where guidance belongs

| Surface | Use it when |
| --- | --- |
| Instructions (`AGENTS.md` and similar) | It applies to most tasks: defaults, safety rules, tool preferences. Skills are selected per task, so they cannot guarantee always-on behaviour |
| Task skill | A reusable workflow for certain tasks needs inputs, guardrails, or validation, and works across repositories |
| Reference skill | The value is finding conventions, patterns, or lookups quickly |
| Specialised agent (`agents/`) | It needs a named role or persona, deep state, or strong orchestration |
| Extension | Behaviour must be enforced deterministically at runtime |
| MCP | It connects to an external system |

If a skill accumulates repository policy, one-off steps, or orchestration for one environment, move that material out.
