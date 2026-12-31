# D1 recovery and imports

## Remote drift or partial apply

1. Compare, in order: migration files in git, the applied ledger (`d1_migrations` or the configured `migrations_table`), and the live schema.

   ```bash
   npx wrangler d1 migrations list <DB> --remote
   npx wrangler d1 execute <DB> --remote --command "<sql>"
   ```

2. Before any destructive repair, capture a safety point:

   ```bash
   npx wrangler d1 export <DB> --remote --output=./backup.sql
   # or
   npx wrangler d1 time-travel info <DB> --timestamp <RFC3339>
   ```

3. Repair with a new corrective forward migration. Use `time-travel restore` only for explicit disaster recovery, once the restore trade-off is understood.

## SQLite dump import

- Prefer running the repo's existing migrations first, then a data-only import.
- If the dump must define the schema, create an explicit baseline that matches it exactly before later migrations resume.
- Clean the dump and tell the user what you changed:
  - remove `BEGIN TRANSACTION` and `COMMIT`
  - remove any `CREATE TABLE _cf_KV ...` definition
  - split oversized multi-row `INSERT`s if D1 reports `Statement too long`
- Watch for foreign-key ordering, virtual tables during export or import, and SQLite-only objects that don't belong in migration history.
- Import with the repo wrapper or `npx wrangler d1 execute <DB> --local --file=<dump.sql>`. Validate locally before using `--remote`.
