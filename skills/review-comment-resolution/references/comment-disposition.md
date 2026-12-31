# Comment disposition

| Disposition | When | Action |
| --- | --- | --- |
| Valid | A real bug, correctness gap, unsafe assumption or missing test; it still applies to the current diff; the direction fits repository patterns | Fix it directly and keep the change small. Add or adjust validation when regression-prone |
| Partially valid | The concern is real, but the suggested fix is too broad or slightly off, or it points at a symptom | Fix the real problem, not the exact wording. Be ready to explain the narrower choice |
| Not valid | The code already handles it, the suggestion would break behavior or conventions, or the reviewer missed context, tests or constraints | Do not change the code. Keep a concise, evidence-backed rationale |
| Superseded | The code has changed since the comment, or another fix in the batch covers it | Do not duplicate the change. Note that the current head covers it |
| Not actionable yet | It needs product direction, architectural approval or a scope increase the user did not ask for, or belongs in a follow-up issue | Do not implement speculatively. Record the blocker or follow-up |
