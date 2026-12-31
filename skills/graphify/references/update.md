# graphify reference: incremental update and cluster-only

Load this only for `--update` or `--cluster-only`. `pipeline` and the step names are defined in [`default-build-workflow.md`](default-build-workflow.md).

## For --update

Re-extracts only new or changed files.

1. `pipeline update-detect INPUT_PATH` compares the corpus with the saved manifest and ends with a `MODE` line:

   | Mode | Then |
   | --- | --- |
   | `none` | Tell the user nothing changed and stop |
   | `deletions-only` | Go to step 2 |
   | `code-only` | Print `[graphify update] Code-only changes detected - skipping semantic extraction (no LLM needed)`, run `pipeline ast`, then `pipeline merge-extract --code-only`. No subagents |
   | `semantic` | Run all of Step 3 (Parts A-C); it sees only the changed files |

2. `pipeline update-merge` backs up `graph.json`, replaces the nodes of changed files, prunes deleted ones, and saves the manifest.
3. Run Step 4, then `pipeline update-diff` to show what changed; it also removes the backup.
4. Run Steps 5-7.

## For --cluster-only

Re-cluster the existing graph without extraction:

```bash
graphify cluster-only .
```

Then run Steps 5-7.
