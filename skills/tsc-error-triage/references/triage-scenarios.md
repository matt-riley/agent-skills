# Triage scenarios

| Scenario | What it usually means | First move |
| --- | --- | --- |
| One type change fans out into many assignment errors | A shared source type or helper regressed | Fix the shared export, helper, or generic before touching consumers |
| A new `TS2305`/missing export error appears before many downstream failures | The import surface or re-export chain broke | Inspect the defining module and the barrel/re-export path |
| `TS7006` implicit `any` starts after a wrapper/refactor | A callback signature or generic context was lost | Restore the source function type instead of annotating every caller |
| `cannot find module` or duplicate symbol errors follow a config change | `tsconfig`, paths, or declaration resolution changed | Check the active config boundary before editing imports broadly |
| Leaf errors mention `string \| undefined` vs `string` after a shared helper change | The helper is now too weakly typed | Tighten the helper return type, then rerun before fixing call sites |
