# Context-needs output

Use this when missing repository context, not unclear intent, is the blocker.

```md
## Files I need

### Must see
- `src/router.ts` - main dispatch logic for the reported behaviour

### Should see
- `src/router.test.ts` - nearest tests for the same surface

### Already have
- `package.json` - confirms entry points and scripts

### Uncertainties
- Whether a shared helper configures this behaviour
```

Keep "Must see" to files required for a correct answer or safe change, and justify each one. "Should see" files improve confidence but do not block. List open questions under "Uncertainties" instead of guessing.
