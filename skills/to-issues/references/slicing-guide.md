# Slicing guide

A slice is a thin end-to-end path that delivers one narrow capability. It crosses only the layers it needs, has a clear acceptance boundary, and can be understood, assigned, and verified on its own.

| Avoid: a layer or vague activity | Prefer: a verifiable capability |
| --- | --- |
| "Database changes" | "Add retry-state persistence and expose it in the existing admin status view" |
| "API work", "Frontend implementation" | "Allow one offline draft to sync after reconnect, with conflict messaging for stale revisions" |
| "Write tests", "Refactor auth module" | "Support the first billing retry notification from failed payment through visible account status" |

Keep a small, single-outcome feature as one slice.

## `AFK` or `HITL`

- `AFK` (default): acceptance criteria are settled, and the work can be implemented, reviewed, and merged without a human decision outside the normal coding workflow.
- `HITL`: needs a design review, architecture decision, or sign-off; its criteria depend on a choice not yet made; or it mainly resolves uncertainty. Record the reason.

## Dependencies

- Add a blocker only when the next slice cannot work without it, not for convenience.
- Keep chains shallow. If a thin enabling slice lets two others run in parallel, keep them separate.
