# graphify reference: extra exports and benchmark

Run each command only when its flag was given, and before Step 7 cleanup.

| Flag | Command |
| --- | --- |
| `--wiki` | `graphify export wiki` (needs `.graphify_labels.json`) |
| `--svg` | `graphify export svg` |
| `--graphml` | `graphify export graphml` |
| `--neo4j` | `graphify export neo4j` (Cypher file for manual import) |
| `--neo4j-push <uri>` | `graphify export neo4j --push bolt://localhost:7687 --user neo4j --password PASSWORD` |
| `--mcp` | `$(cat graphify-out/.graphify_python) -m graphify.serve graphify-out/graph.json` |

**Neo4j push:** the URI and user shown are the defaults. Ask the user for credentials if not provided. It uses MERGE, so re-running creates no duplicates.

**MCP:** a stdio server with the tools `query_graph`, `get_node`, `get_neighbors`, `get_community`, `god_nodes`, `graph_stats`, and `shortest_path`. For Claude Desktop, add to `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "graphify": {
      "command": "python3",
      "args": ["-m", "graphify.serve", "/absolute/path/to/graphify-out/graph.json"]
    }
  }
}
```

`command` must be an interpreter that can import graphify: use the path in `graphify-out/.graphify_python` if `python3` cannot.

**Benchmark:** if `total_words` in `graphify-out/.graphify_detect.json` exceeds 5,000, run `graphify benchmark` and print its output in chat. Otherwise skip it silently: for a small corpus the value is structure, not token savings.
