# Cloudflare D1 migrations

If schema and migration files are unchanged, stop: binding drift or a runtime query bug is not a migration task.

## 1. Confirm the contract

Read `wrangler.toml`, `wrangler.json` or `wrangler.jsonc` before suggesting paths or commands. For the target `d1_databases` entry, record:

- binding name and `database_name`; with several databases or environments, name the exact target in every step
- `preview_database_id`, if present
- custom `migrations_dir` or `migrations_table` (the default ledger is `d1_migrations`); use the custom name in every ledger query
- the local persistence path, if the repo uses `--persist-to`

Prefer repo wrappers (`package.json` scripts, Make targets, CI commands) once you know which Wrangler commands and environments they map to.

## 2. Create

```bash
npx wrangler d1 migrations create <DB> <message>
```

- Write SQLite-compatible SQL in the generated file.
- D1 is forward-only: no `down` sections, and never edit an applied migration.
- If the migration temporarily violates foreign keys, set `PRAGMA defer_foreign_keys = true` at that point in the SQL.
- Backfills must still work from a clean database.

## 3. Validate locally

```bash
npx wrangler d1 migrations list <DB> --local
npx wrangler d1 migrations apply <DB> --local
npx wrangler d1 execute <DB> --local --command "SELECT name, sql FROM sqlite_master"
```

Add `--persist-to <dir>` to every local list, apply and execute command when the repo uses a custom location; otherwise you inspect the wrong database. Then run the repo's tests or `wrangler dev` path.

## 4. Promote

Local, preview and remote state are independent: a clean apply in one proves nothing about the others. List and review pending files before each apply.

1. **Preview**, only when `preview_database_id` or the repo workflow configures it. Otherwise say there is no preview stage and go from local to remote.

   ```bash
   npx wrangler d1 migrations list <DB> --preview
   npx wrangler d1 migrations apply <DB> --preview
   ```

2. **Remote**, once the earlier environments are aligned.

   ```bash
   npx wrangler d1 migrations list <DB> --remote
   npx wrangler d1 migrations apply <DB> --remote
   ```

D1 captures a backup during apply and rolls back a failed migration. That does not replace inspection.

## 5. Verify

In each targeted environment, confirm the expected `migrations list` state and inspect the schema and ledger with `wrangler d1 execute`. Don't rely on success text alone. Finish with the repo's tests, `wrangler dev` or build checks.

For drift, half-applied migrations or SQL imports, follow [recovery and imports](cloudflare-d1-migrations-recovery-and-imports.md).
