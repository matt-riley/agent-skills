# Catalog standard

A skill packages conventions, edge cases, and repeatable procedures that an agent would not already know. Leave out general knowledge of programming, HTTP, SQL, or testing.

`_shared/validate-skills.py` and `scripts/validate-skill-library.mjs` enforce names, frontmatter shape, heading order, links, licence, OpenAI metadata, versions, and paired evals. Run them instead of checking those by hand. This file covers what they cannot judge.

## Package

| Path | Contents |
| --- | --- |
| `SKILL.md` | Triggers, first action, decisions, guardrails, and proof of success |
| `agents/openai.yaml` | Codex metadata; required for every active skill |
| `references/` | Lookup detail, rare cases, and decision rules |
| `evals/` | Trigger prompts and workflow assertions; required for `stable` skills |
| `scripts/` | Opt-in: only for repeated fragile logic or valuable deterministic checks |
| `assets/` | Opt-in: only for templates or resources the agent copies |

Use the smallest set that works. A short workflow may need no `references/`, `scripts/`, or `assets/`. Never create empty or placeholder files to match this table.

- **Say each thing once.** Keep example prompts and expected behaviour in `evals/`, not in a reference such as `examples.md`. A rule that a validator enforces needs no prose checklist.
- **Name references for what they teach**, such as `failure-modes.md`. In `SKILL.md`, say when to read each one.
- **Omit sections that add no signal.** `assets/skill-template.md` shows what each canonical heading is for.
- **Keep skills reusable.** Move repository policy, one team's process, and stateful orchestration elsewhere; see `layering-guide.md`.

## Triggering

The description alone must let an agent decide whether to use the skill. State the purpose and concrete request patterns from the user's point of view, plus a boundary where a neighbouring skill overlaps. Do not name only a domain or summarise the workflow. Test it with one prompt that should trigger and one near miss that should not.

See `frontmatter-contract.md` for fields and values.

## New or renamed skills

1. Copy `assets/new-skill-starter/` to `skills/<name>/`. Replace every placeholder and delete what you do not need.
2. Add the skill to the chooser in `skills/README.md`.
3. Add it to `release-please-config.json` and `.release-please-manifest.json`, with a matching `metadata.version`.
4. After a rename, update links from other skills in the same change.

## Validation

```bash
# Whole catalog
python _shared/validate-skills.py skills
# Stricter authoring checks for one skill
node skills/skill-creator/scripts/validate-skill-library.mjs skills/<name>/SKILL.md
# Behaviour of one skill; add --static to check fixtures without the Copilot CLI
python _shared/run-trigger-evals.py skills/<name>/evals/trigger-queries.json
python _shared/run-functional-evals.py skills/<name>/evals/evals.json
```

When handing over a skill, give commands with its own path, not `skill-creator`'s. Then try it on real tasks and refine the wording from what goes wrong. If a skill works but is unmeasured, add evals before rewriting it.
