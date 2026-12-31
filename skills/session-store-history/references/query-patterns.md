# Query patterns for session-store-history

## Table choice by question type

| Question | Tables | Pattern |
| --- | --- | --- |
| What did I work on recently? | `sessions`, `turns` | Filter on `timestamp` or `created_at`, newest first. `turn_index = 0` holds the original ask |
| Have I worked on X before? | `search_index`, `turns`, `checkpoints` | Expand X, use `MATCH 'term1 OR term2'`, then `LIKE` where tokenization may miss |
| How did I handle X? | `search_index`, `checkpoints`, `turns` | Search broadly, then extract the approach from the checkpoint or answer, not just a session list |
| Which session changed file Y? | `session_files`, `sessions` | Filter `file_path LIKE '%Y%'` and join for repo, branch and time. Read turns only for candidate sessions |
| Which PR, issue or commit was tied to Z? | `session_refs`, `sessions` | Filter `ref_type` and `ref_value`. If the ref is unknown, search turns or checkpoints first |

## Query expansion rules

Do not search only the user's literal phrase when the request is conceptual.

Examples:

- `bug` -> `bug OR fix OR error OR crash OR regression OR debug`
- `auth` -> `auth OR login OR token OR JWT OR session OR OAuth`
- `performance` -> `performance OR perf OR slow OR optimize OR latency OR cache`
- `UI` -> `UI OR component OR layout OR styling OR CSS OR rendering`

Combine:

1. FTS5 with `OR`
2. `LIKE` for broad substring coverage
3. Structured filters when the user gives a repo, branch, file, issue, or PR

## Query shapes

### Broad concept search

```sql
SELECT content, session_id, source_type
FROM search_index
WHERE search_index MATCH 'auth OR login OR token OR JWT OR session'
ORDER BY rank
LIMIT 10;
```

### Recent history with original asks

```sql
SELECT s.id, s.repository, s.branch, t.timestamp, substr(t.user_message, 1, 200) AS ask
FROM sessions s
JOIN turns t ON t.session_id = s.id AND t.turn_index = 0
WHERE t.timestamp >= date('now', '-7 days')
ORDER BY t.timestamp DESC
LIMIT 20;
```

### File-based lookup

```sql
SELECT s.id, s.repository, s.branch, s.summary, sf.file_path
FROM session_files sf
JOIN sessions s ON s.id = sf.session_id
WHERE sf.file_path LIKE '%auth/service.go%'
ORDER BY s.created_at DESC
LIMIT 20;
```

### PR linkage

```sql
SELECT s.id, s.repository, s.branch, s.summary
FROM session_refs sr
JOIN sessions s ON s.id = sr.session_id
WHERE sr.ref_type = 'pr' AND sr.ref_value = '42';
```

## Result synthesis checklist

- Name the strongest matching session or top few sessions.
- Say **why** each one matched: turn text, checkpoint, file edit, or ref.
- Preserve the user's scope: recent, historical, repo-specific, or ref-specific.
- Call out ambiguity when multiple sessions plausibly fit.
