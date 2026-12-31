# Integrity patterns

Details behind [`integrity.py`](../scripts/integrity.py).

## Manifest format

```json
{
  "plugin_name": "my-plugin",
  "generated_at": "2026-04-01T03:00:00+00:00",
  "algorithm": "sha256",
  "file_count": 2,
  "files": {
    ".claude-plugin/plugin.json": "<64 hex characters>",
    "README.md": "<64 hex characters>"
  },
  "manifest_hash": "<64 hex characters>"
}
```

`manifest_hash` is the SHA-256 of all file hashes joined in sorted path order. It catches a partly edited manifest, not a regenerated one. `INTEGRITY.json` itself is not hashed.

Excluded from hashing: `.git`, `__pycache__`, `node_modules`, `.venv`, `.pytest_cache`, `.DS_Store`, `Thumbs.db`. Excluded directories that exist are reported as `NOT CHECKED`; do not ship them. Symbolic links inside the package are an error.

## Dependency audit

| File | Pinned means |
| --- | --- |
| `package.json` | Exact version, full commit, or a workspace or local path. Peer ranges are ignored |
| `requirements*.txt`, `pyproject.toml` | `==` without a wildcard, a file hash or a full commit |
| `.mcp.json` | Exact package version for `npx`, `uvx` and similar launchers; `@sha256:` for `docker` |

Only files at the top of the package are read, and lockfiles are not considered. Servers that run another command or a remote URL are listed as `NOT CHECKED`.

## Promotion gate

`gate` passes only when all three checks pass, and a check that errors counts as failed:

- `integrity`: the same as `verify`.
- `required_files`: `README.md`, or the files given with `--require`, plus `.github/plugin/plugin.json` or `.claude-plugin/plugin.json`.
- `pinned_deps`: the same as `audit`.
