# CI integration

Copy the reviewed `integrity.py` into the repository, because CI does not have this skill installed. Protect the script and the manifest with the same review rules as the plugin.

```yaml
- name: Verify plugin integrity
  env:
    PLUGIN_DIR: ${{ matrix.plugin || '.' }}
  run: python3 tools/integrity.py verify "$PLUGIN_DIR"
```

Before promotion, run the full gate instead. A non-zero exit fails the job, so do not add `continue-on-error`:

```yaml
- name: Promotion gate
  env:
    PLUGIN_DIR: ${{ matrix.plugin || '.' }}
  run: python3 tools/integrity.py gate "$PLUGIN_DIR"
```

## When to run

- As a required check on pull requests, so a change without a regenerated manifest fails.
- Before any staging or production promotion.
- On a schedule against deployed directories, with `--manifest` pointing to the manifest from the reviewed commit.
