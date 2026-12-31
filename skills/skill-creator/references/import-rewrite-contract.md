# Importing an upstream skill

Rewrite the skill to fit this catalog; do not copy it. `catalog-standard.md` wins over upstream conventions.

## Keep

- The central workflow, technique, or pattern.
- Examples, schemas, and support files that save repeated work.
- Safety rules. Where upstream and local rules differ, keep the stricter one.

## Change or remove

- Move attribution (`author`, `inspired-by`, `github-*`) to the commit message or `PROVENANCE.md`.
- Rewrite descriptions that lead with a domain label or workflow summary as trigger conditions.
- Map headings to the canonical ones.
- Replace hard-coded paths with portable ones.
- Replace unsafe Git automation. Do not use `git reset --hard` as a loop's revert step or `git commit --amend` in repeated sequences. Work on a dedicated branch and undo with `git revert HEAD --no-edit`.
- Move long inline code and lookup tables to `references/` or `assets/`.
- Keep a script only if it is generic, self-contained, and not already covered by a validator. Otherwise rewrite or remove it.
- State what to gather instead of scripting a questionnaire, and turn all-caps warnings into guardrails.

Finish by checking the boundary against neighbouring skills, then run the validation in `catalog-standard.md`. Reading the result cold, the next action should be obvious within seconds.
