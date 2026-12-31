# graphify reference: query, path, explain

Load this for a question against an existing graph, or for `/graphify path` or `/graphify explain`. If `graphify-out/graph.json` is missing, stop and tell the user to run `/graphify <path>` first.

## Commands

| Mode | Flag | Best for |
| --- | --- | --- |
| BFS (default) | none | "What is X connected to?" Broad context, nearest neighbors first |
| DFS | `--dfs` | "How does X reach Y?" One chain or dependency path |

Prefer the CLI:

```bash
graphify query "QUESTION" [--dfs] [--budget 3000]
```

If it is unavailable, and for `path` and `explain`, use the bundled script. It matches nodes by label, needs only NetworkX, and runs from the project root (`<skill-dir>` holds this skill's `SKILL.md`):

```bash
PY=$(cat graphify-out/.graphify_python)
"$PY" <skill-dir>/scripts/query_graph.py query "QUESTION" [--dfs] [--budget N]   # default budget 2000 tokens
"$PY" <skill-dir>/scripts/query_graph.py path "NODE_A" "NODE_B"                  # shortest path
"$PY" <skill-dir>/scripts/query_graph.py explain "NODE_NAME"                     # one node and its connections
```

## Answer

- Use **only** what the graph contains, and quote `source_location` for specific facts. If the graph lacks the information, say so; never invent edges.
- `path`: explain what each hop means and why it matters.
- `explain`: in 3-5 sentences, say what the node is, what it connects to, and why that matters, citing source locations.

## Save the result

After answering, save it so the next `--update` adds this Q&A to the graph:

```bash
$(cat graphify-out/.graphify_python) -m graphify save-result --question "QUESTION" --answer "ANSWER" --type query --nodes NODE1 NODE2
```

Use the user's verbatim question, your full answer, and the labels you cited. For the other commands:

- `path`: `--question "Path from NODE_A to NODE_B" --type path_query --nodes NODE_A NODE_B`
- `explain`: `--question "Explain NODE_NAME" --type explain --nodes NODE_NAME`
