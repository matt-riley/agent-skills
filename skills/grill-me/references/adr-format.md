# ADR format

Offer an ADR only when the decision is all three:

1. **Hard to reverse:** changing it later has a real cost.
2. **Surprising without context:** a reader would wonder why, or "fix" it.
3. **A real trade-off:** genuine alternatives existed.

Typical cases are architectural shape, integration between contexts, technology with lock-in, ownership boundaries, deliberate departures from the obvious approach, constraints the code does not show (compliance, contractual latency), and non-obvious rejections.

Save it as `docs/adr/NNNN-slug.md`, using the highest existing number plus one. Create the directory with the first ADR.

```md
# {Short title of the decision}

{1–3 sentences: the context, the decision, and why.}
```

One paragraph is enough. Add these only when they help:

- **Status** frontmatter: `proposed | accepted | deprecated | superseded by ADR-NNNN`
- **Considered Options:** rejected alternatives worth remembering
- **Consequences:** non-obvious downstream effects
