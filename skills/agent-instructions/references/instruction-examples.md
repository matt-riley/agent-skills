# Instruction examples

## Lines that fail

| Topic | Fails | Why |
| --- | --- | --- |
| TypeScript | "Always use TypeScript 5.x. Avoid `any`." | Visible in `package.json` and `tsconfig.json` |
| Terraform | "State is stored in S3, configured in `backend.hcl`." | Visible in the file it names |
| Go errors | "Return errors when something goes wrong." | Generic |
| Directories | "`src/` has source, `test/` has tests." | Visible in the tree |
| Git | "Commit often with descriptive messages." | Generic, and enforced in review |
| Node | "Uses Node 20 and npm. Run `npm install`." | Visible in `.nvmrc` and the lockfile |
| Verification | "Always check that your changes work." | Prevents no specific mistake |

## Lines that pass

**TypeScript: how to satisfy an enforced rule**

> Avoid `any` in source files; use `unknown` at module boundaries and narrow with type guards.

**Terraform: a version trap**

> When bumping Terraform to 1.6+, migrate ALL S3 backend `assume_role` config from flat attributes (`role_arn`, `session_name`) to a nested `assume_role = { role_arn, tags }` object. The flat form causes `unexpected attribute` errors at plan time. This applies to `backend.hcl` AND `data "terraform_remote_state"` blocks.

**Go: a helper that is easy to miss, with a place to look**

> Handlers return `(statusCode int, body interface{})`. Wrap errors with the shared `errorResponse()` helper; see `handlers.go`.

**Directories: behavior that names do not reveal**

> The test runner auto-discovers `src/handlers/` but not `src/lib/`. Import shared utilities explicitly in tests.

**Signing: an operational gate and its recovery step**

> Sign commits via 1Password SSH signing (`op-ssh-sign`). Unsigned or GPG-signed commits are rejected. If signing fails, verify the 1Password setup and approve the authorization in the app.

**Node: a mismatch that misleads debugging**

> Volta pins Node and npm. Install it before running npm commands; other versions cause test failures that CI does not show.

**Learned rule: a repeated mistake, with its diagnostic**

> Run `tsc --build` with the version in `node_modules`, not a global `tsc`, which can mask real errors. If local and CI errors differ, compare `npx tsc --version` with `package.json`.

These are illustrations. Verify the equivalent facts in the target repository before writing them down.
