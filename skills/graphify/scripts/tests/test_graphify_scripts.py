"""Tests for the bundled scripts. `graphify` and `networkx` are replaced by small stand-ins,
so these cover the scripts' own state handling, not the real packages."""
import contextlib
import io
import json
import os
import subprocess
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest import mock

SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))
import pipeline
import query_graph


class Graph:
    def __init__(self, directed=False):
        self.directed, self.graph, self._nodes, self.adjacent = directed, {}, {}, {}

    def add(self, nodes, edges):
        for node in nodes:
            self._nodes[node["id"]] = {k: v for k, v in node.items() if k != "id"}
            self.adjacent.setdefault(node["id"], {})
        for edge in edges:
            data = {k: v for k, v in edge.items() if k not in ("source", "target")}
            self.adjacent[edge["source"]][edge["target"]] = data
            self.adjacent[edge["target"]][edge["source"]] = data
        return self

    @property
    def nodes(self):
        graph = self

        class View(dict):
            def __call__(self, data=False):
                return list(graph._nodes.items()) if data else list(graph._nodes)
        return View(self._nodes)

    def edges(self, data=False):
        return [(a, b, d) for a in self.adjacent for b, d in self.adjacent[a].items() if a < b]

    def neighbors(self, node):
        return iter(self.adjacent[node])

    def __getitem__(self, node):
        return self.adjacent[node]

    def is_multigraph(self):
        return False

    def number_of_nodes(self):
        return len(self._nodes)

    def number_of_edges(self):
        return len(self.edges())


def build_from_json(data, directed=False):
    return Graph(directed).add(data["nodes"], data["edges"])


def build_merge(extractions, graph_path, prune_sources):
    old = json.loads(Path(graph_path).read_text())
    kept = [n for n in old["nodes"] if n["source_file"] not in (prune_sources or [])]
    return Graph().add(kept + extractions[0]["nodes"], extractions[0]["edges"])


def stand_ins(**modules):
    package = types.ModuleType("graphify")
    result = {"graphify": package}
    for name, attributes in modules.items():
        module = types.ModuleType(f"graphify.{name}")
        vars(module).update(attributes)
        result[f"graphify.{name}"] = module
    return mock.patch.dict(sys.modules, result)


def node(name, source="a.py"):
    return {"id": name, "label": name, "source_file": source}


class ScriptTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.addCleanup(os.chdir, os.getcwd())
        self.root = Path(tmp.name)
        os.chdir(self.root)
        self.out = self.root / "graphify-out"
        self.out.mkdir()

    def put(self, name, data):
        (self.out / name).write_text(json.dumps(data))

    def get(self, name):
        return json.loads((self.out / name).read_text())

    def run_script(self, module, *args):
        with mock.patch.object(sys, "argv", ["script", *args]), \
                contextlib.redirect_stdout(io.StringIO()) as out, contextlib.redirect_stderr(out):
            module.main()
        return out.getvalue()


class PipelineTests(ScriptTests):
    def test_missing_state_names_the_file(self):
        with self.assertRaisesRegex(SystemExit, "graphify_detect.json is missing"):
            self.run_script(pipeline, "ast")

    def test_merge_semantic_stops_when_most_chunks_are_missing(self):
        self.put(".graphify_chunk_01.json", {"nodes": [node("a")], "edges": []})
        with self.assertRaisesRegex(SystemExit, "more than half"):
            self.run_script(pipeline, "merge-semantic", "--expected", "3")

    def test_merge_semantic_combines_cache_and_reports_bad_chunk(self):
        self.put(".graphify_chunk_01.json", {"nodes": [node("a")], "edges": [], "input_tokens": 5})
        self.put(".graphify_chunk_02.json", {"nodes": [node("b")], "edges": []})
        (self.out / ".graphify_chunk_03.json").write_text("not json")
        self.put(".graphify_cached.json", {"nodes": [node("a"), node("c")], "edges": [], "hyperedges": []})
        with stand_ins(cache={"save_semantic_cache": lambda nodes, edges, hyperedges: len(nodes)}):
            output = self.run_script(pipeline, "merge-semantic", "--expected", "3")
        self.assertIn(".graphify_chunk_03.json is not a valid extraction", output)
        merged = self.get(".graphify_semantic.json")
        self.assertEqual([n["id"] for n in merged["nodes"]], ["a", "c", "b"])
        self.assertEqual(merged["input_tokens"], 5)

    def test_merge_extract_prefers_ast_nodes(self):
        self.put(".graphify_ast.json", {"nodes": [{**node("a"), "from": "ast"}], "edges": []})
        self.put(".graphify_semantic.json", {"nodes": [{**node("a"), "from": "llm"}, node("b")], "edges": []})
        self.run_script(pipeline, "merge-extract")
        nodes = self.get(".graphify_extract.json")["nodes"]
        self.assertEqual([(n["id"], n.get("from")) for n in nodes], [("a", "ast"), ("b", None)])

    def build_and_label(self, *flags):
        reported = []
        self.put(".graphify_extract.json", {"nodes": [node("a")], "edges": []})
        self.put(".graphify_detect.json", {"files": {}})
        self.put(".graphify_labels.json", {"0": "Core"})
        with stand_ins(
            analyze={"god_nodes": lambda g: [], "surprising_connections": lambda g, c: [],
                     "suggest_questions": lambda g, c, labels: []},
            build={"build_from_json": build_from_json},
            cluster={"cluster": lambda g: {0: list(g.nodes)}, "score_all": lambda g, c: {0: 0.5}},
            export={"to_json": lambda g, c, path: None},
            report={"generate": lambda graph, *args, **kwargs: reported.append(graph.directed) or ""},
        ):
            self.run_script(pipeline, "build", *flags)
            self.run_script(pipeline, "label")
        return reported

    def test_label_keeps_the_direction_used_by_build(self):
        self.assertEqual(self.build_and_label("--directed"), [True, True])
        self.assertEqual(self.build_and_label(), [False, False])

    def test_deletions_only_update_ignores_a_stale_extraction(self):
        self.put(".graphify_incremental.json", {"new_total": 0, "deleted_files": ["gone.py"], "files": {}})
        self.put(".graphify_extract.json", {"nodes": [node("stale")], "edges": []})
        self.put("graph.json", {"nodes": [node("kept"), node("old", "gone.py")], "links": []})
        with stand_ins(build={"build_merge": build_merge}, detect={"save_manifest": lambda files: None}):
            self.run_script(pipeline, "update-merge")
        self.assertEqual([n["id"] for n in self.get(".graphify_extract.json")["nodes"]], ["kept"])
        self.assertTrue((self.out / ".graphify_old.json").exists())

    def test_finish_adds_to_cost_and_removes_intermediates(self):
        saved = []
        self.put("cost.json", {"runs": [{}], "total_input_tokens": 10, "total_output_tokens": 1})
        self.put(".graphify_detect.json", {"files": {"code": ["changed"]}, "all_files": {"code": ["all"]}})
        self.put(".graphify_extract.json", {"input_tokens": 5, "output_tokens": 2})
        with stand_ins(detect={"save_manifest": saved.append}):
            self.run_script(pipeline, "finish")
        cost = self.get("cost.json")
        self.assertEqual((cost["total_input_tokens"], cost["total_output_tokens"], len(cost["runs"])), (15, 3, 2))
        self.assertEqual(saved, [{"code": ["all"]}])
        self.assertEqual([p.name for p in self.out.iterdir()], ["cost.json"])


class QueryTests(ScriptTests):
    def query(self, *args):
        edges = [{"source": a, "target": b, "relation": "calls", "confidence": "EXTRACTED"}
                 for a, b in (("alpha", "beta"), ("beta", "gamma"))]
        self.put("graph.json", {"nodes": [node(n) for n in ("alpha", "beta", "gamma", "lonely")], "links": edges})
        readwrite = types.ModuleType("networkx.readwrite")
        readwrite.json_graph = types.SimpleNamespace(
            node_link_graph=lambda data, edges: Graph().add(data["nodes"], data[edges]))
        with mock.patch.dict(sys.modules, {"networkx": types.ModuleType("networkx"), "networkx.readwrite": readwrite}):
            return self.run_script(query_graph, *args)

    def test_query_reaches_neighbours_but_not_unconnected_nodes(self):
        for flags in ((), ("--dfs",)):
            output = self.query("query", "alpha", *flags)
            self.assertIn("NODE gamma", output)
            self.assertIn("EDGE alpha --calls [EXTRACTED]--> beta", output)
            self.assertNotIn("lonely", output)

    def test_query_budget_and_no_match(self):
        self.assertIn("truncated", self.query("query", "alpha", "--budget", "5"))
        self.assertIn("No matching nodes", self.query("query", "nothing"))

    def test_missing_graph(self):
        with self.assertRaisesRegex(SystemExit, "No graph found"):
            self.run_script(query_graph, "query", "alpha")


class EnsurePythonTests(ScriptTests):
    def setup_with(self, can_import):
        tools = self.root / "bin"
        tools.mkdir(exist_ok=True)
        # Stand-in interpreter: imports succeed or fail as asked, and pip always fails.
        (tools / "python3").write_text(
            "#!/bin/sh\n"
            'case "$*" in\n'
            f'  *"import graphify"*) exit {0 if can_import else 1} ;;\n'
            '  *pip*) echo "network unreachable" >&2; exit 1 ;;\n'
            "esac\n"
            f'exec "{sys.executable}" "$@"\n')
        (tools / "python3").chmod(0o755)
        return subprocess.run(["/bin/bash", str(SCRIPTS / "ensure_python.sh"), "--setup", "."],
                              env={"PATH": f"{tools}:/usr/bin:/bin", "HOME": str(self.root)},
                              capture_output=True, text=True)

    def test_failed_install_leaves_no_markers(self):
        proc = self.setup_with(can_import=False)
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertIn("could not install graphifyy", proc.stderr)
        self.assertEqual(list(self.out.iterdir()), [])

    def test_working_interpreter_is_recorded(self):
        proc = self.setup_with(can_import=True)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual({p.name for p in self.out.iterdir()}, {".graphify_python", ".graphify_root"})


if __name__ == "__main__":
    unittest.main()
