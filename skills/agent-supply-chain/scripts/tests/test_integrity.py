import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import integrity


class IntegrityTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name).resolve() / "plugin"
        self.write("README.md", "hello")
        self.write(".claude-plugin/plugin.json", "{}")

    def write(self, name, text):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)

    def run_cli(self, *args):
        with contextlib.redirect_stdout(io.StringIO()) as out, contextlib.redirect_stderr(io.StringIO()) as err:
            code = integrity.main([args[0], str(self.root), *args[1:]])
        return code, out.getvalue() + err.getvalue()

    def packages(self):
        return {item["package"] for item in integrity.audit(self.root)["findings"]}

    def test_round_trip_and_tampering(self):
        self.assertEqual(self.run_cli("generate")[0], 0)
        self.assertEqual(json.loads((self.root / "INTEGRITY.json").read_text())["file_count"], 2)
        self.assertEqual(self.run_cli("verify")[0], 0)
        self.write("README.md", "changed")
        self.write("backdoor.py", "x")
        (self.root / ".claude-plugin/plugin.json").unlink()
        code, out = self.run_cli("verify")
        self.assertEqual(code, 1)
        for line in ("MODIFIED: README.md", "UNTRACKED: backdoor.py", "MISSING: .claude-plugin/plugin.json"):
            self.assertIn(line, out)

    def test_generate_refuses_to_overwrite(self):
        self.run_cli("generate")
        before = (self.root / "INTEGRITY.json").read_text()
        self.write("README.md", "changed")
        self.assertEqual(self.run_cli("generate")[0], 2)
        self.assertEqual((self.root / "INTEGRITY.json").read_text(), before)
        self.assertEqual(self.run_cli("generate", "--force")[0], 0)

    def test_missing_edited_and_invalid_manifests_error(self):
        self.assertEqual(self.run_cli("verify")[0], 2)
        self.run_cli("generate")
        path = self.root / "INTEGRITY.json"
        data = json.loads(path.read_text())
        for broken in ({**data, "file_count": 9}, {**data, "files": {}}, {**data, "algorithm": "md5"},
                       {**data, "files": {"README.md": "0" * 64}}):
            path.write_text(json.dumps(broken))
            self.assertEqual(self.run_cli("verify")[0], 2)
        path.write_text("not json")
        self.assertEqual(self.run_cli("verify")[0], 2)

    def test_trusted_manifest_catches_regenerated_one(self):
        self.run_cli("generate")
        trusted = self.root.parent / "trusted.json"
        trusted.write_text((self.root / "INTEGRITY.json").read_text())
        self.write("README.md", "changed")
        self.run_cli("generate", "--force")
        self.assertEqual(self.run_cli("verify")[0], 0)
        self.assertEqual(self.run_cli("verify", "--manifest", str(trusted))[0], 1)

    def test_symlink_is_an_error_and_exclusions_are_reported(self):
        self.write("node_modules/a.js", "x")
        self.run_cli("generate")
        self.assertIn("NOT CHECKED: node_modules", self.run_cli("verify")[1])
        (self.root / "link").symlink_to("/etc/hosts")
        self.assertEqual(self.run_cli("verify")[0], 2)

    def test_audit_npm(self):
        self.write("package.json", json.dumps({
            "dependencies": {"exact": "1.2.3", "caret": "^1.2.3", "star": "*", "partial": "1.2",
                             "local": "workspace:*", "alias": "npm:x@1.0.0", "git": f"github:a/b#{'a' * 40}", "branch": "github:a/b#main"},
            "peerDependencies": {"peer": "^1"}}))
        self.assertEqual(self.packages(), {"caret", "star", "partial", "branch"})

    def test_audit_requirements(self):
        self.write("requirements.txt", "# note\n-r other.txt\nexact==1.2\nhashed==1.0 \\\n  --hash=sha256:ab\n"
                   "marked==1.0; python_version < '3.9'\nrange>=1,<2\nbare\nwild==1.*\nextra[x]==2.0\n")
        self.assertEqual(self.packages(), {"range", "bare", "wild"})
        self.assertIn("requirements.txt: included file was not followed: -r other.txt",
                      integrity.audit(self.root)["not_checked"])

    @unittest.skipIf(sys.version_info < (3, 11), "tomllib needs Python 3.11")
    def test_audit_pyproject(self):
        self.write("pyproject.toml", '[project]\ndependencies = ["a==1.0", "b>=1"]\n'
                   '[tool.poetry.dependencies]\npython = "^3.9"\nc = "1.2.3"\nd = "^1.2"\n')
        self.assertEqual(self.packages(), {"b", "d"})

    def test_audit_mcp(self):
        self.write(".mcp.json", json.dumps({"mcpServers": {
            "ok": {"command": "npx", "args": ["-y", "@a/b@1.2.3"]},
            "latest": {"command": "npx", "args": ["@a/b@latest"]},
            "bare": {"command": "uvx", "args": ["tool"]},
            "image": {"command": "docker", "args": ["run", "x:latest"]},
            "local": {"command": "node", "args": ["server.js"]},
            "remote": {"url": "https://x.test"}}}))
        self.assertEqual(self.packages(), {"latest", "bare", "image"})
        self.assertEqual(len(integrity.audit(self.root)["not_checked"]), 2)

    def test_audit_mcp_checks_every_installed_package_and_nothing_else(self):
        self.write(".mcp.json", json.dumps({"mcpServers": {
            "partial": {"command": "npx", "args": ["@scope/pkg@1.2"]},
            "wildcard": {"command": "npx", "args": ["@scope/pkg@1.2.x"]},
            "mixed": {"command": "npx", "args": ["-p", "unpinned", "-p", "pinned@1.2.3", "run-it"]},
            "argument": {"command": "npx", "args": ["-y", "pkg", "/data/x@1.2.3"]},
            "with": {"command": "uvx", "args": ["--with", "extra", "tool==1.2.3"]},
            "both": {"command": "npx", "args": ["--package=a@1.2.3", "-p", "b@2.0.0", "cmd"]},
            "python": {"command": "uvx", "args": ["--python", "3.12", "--from", "tool==1.2", "cmd"]},
            "spec": {"command": "pipx", "args": ["run", "--spec", "tool==1.2.3", "cmd"]},
            "server-option": {"command": "npx", "args": ["pkg@1.2.3", "-p", "8080"]}}}))
        found = [(f["package"], f["version"]) for f in integrity.audit(self.root)["findings"]]
        self.assertEqual(found, [("partial", "@scope/pkg@1.2"), ("wildcard", "@scope/pkg@1.2.x"),
                                 ("mixed", "unpinned"), ("argument", "pkg"), ("with", "extra")])

    def test_gate(self):
        self.assertEqual(self.run_cli("gate")[0], 1)
        self.run_cli("generate")
        self.assertEqual(self.run_cli("gate")[0], 0)
        self.assertEqual(self.run_cli("gate", "--require", "LICENSE")[0], 1)
        self.write("package.json", "{broken")
        self.run_cli("generate", "--force")
        code, out = self.run_cli("gate")
        self.assertEqual(code, 1)
        self.assertIn("pinned_deps: FAIL", out)

    def test_missing_directory(self):
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(integrity.main(["verify", str(self.root / "nope")]), 2)


if __name__ == "__main__":
    unittest.main()
