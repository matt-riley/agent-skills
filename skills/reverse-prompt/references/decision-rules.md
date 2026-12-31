# Decision rules

## Mode

| Request | Mode |
| --- | --- |
| Asks to improve, sharpen, or reverse-prompt a request, or for the "best prompt", without asking for the work | `rewrite-and-return` |
| Asks for the rewrite and the work: "then do it", "then execute", "before you start", "improve this and act on it" | `rewrite-and-proceed` |
| Intent is still unclear after rewriting | `rewrite-and-return` |
| The rewrite needs a different phase from the one the user implied | `rewrite-and-return`, recommending that phase |
| Asks for the work only, or is already specific | Skip this skill and do the work |
| Wants prompt rewriting always on, injected automatically, or enforced as policy | Not a per-request rewrite; use repository instructions or an extension |

## Blockers

Stop at the rewritten brief and name the blocker when:

- the target cannot be inferred safely, as in "update the broken workflow" with several candidates
- goals or constraints conflict in a way that changes the work
- choosing the next phase would be a guess
- the change needs a completion check and the repository offers no safe default

## Next phase

- **research:** codebase state, dependency behaviour, or context is unknown.
- **plan:** the outcome is clear, but the work is multi-step, cross-file, or risky.
- **implement:** the target, constraints, and validation path are concrete.

## Output

- `rewrite-and-return`: the brief, assumptions or blockers, and the recommended phase.
- `rewrite-and-proceed`: a short note of assumptions, then straight into the phase.
