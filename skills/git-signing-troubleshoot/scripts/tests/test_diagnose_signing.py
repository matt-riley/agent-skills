import base64
import contextlib
import hashlib
import io
import json
import os
import socket
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import diagnose_signing as ds

BLOB = base64.b64encode(b"not a real key").decode()
PUBLIC = f"ssh-ed25519 {BLOB} person@example.test"
PRINT = "SHA256:" + base64.b64encode(hashlib.sha256(b"not a real key").digest()).decode().rstrip("=")


class DiagnoseTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(dir="/tmp")  # short path: Unix socket names are limited
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.repo = self.root / "repo"
        # Isolate the tests from the developer's own Git config.
        self.env = {"PATH": os.environ["PATH"], "HOME": tmp.name, "GIT_CONFIG_NOSYSTEM": "1",
                    "GIT_CONFIG_GLOBAL": str(self.root / "global")}
        patcher = mock.patch.dict(os.environ, self.env, clear=True)
        patcher.start()
        self.addCleanup(patcher.stop)
        subprocess.run(["git", "init", "-q", str(self.repo)], check=True)

    def config(self, *args):
        subprocess.run(["git", "-C", str(self.repo), "config", *args], check=True)

    def program(self, name, body="exit 0"):
        path = self.root / name
        path.write_text(f"#!/bin/sh\n{body}\n")
        path.chmod(0o755)
        return str(path)

    def agent(self, output, code=0):
        """Listen on a socket and answer `ssh-add` from the test."""
        path = str(self.root / "agent.sock")
        server = socket.socket(socket.AF_UNIX)
        server.bind(path)
        self.addCleanup(server.close)
        self.env["SSH_AUTH_SOCK"] = path

        def runner(command, cwd=None):
            return (code, output) if command[0] == "ssh-add" else ds.run(command, cwd)
        return runner

    def diagnose(self, runner=ds.run):
        return ds.diagnose(str(self.repo), self.env, runner)

    def test_missing_program(self):
        self.config("gpg.format", "ssh")
        self.config("gpg.ssh.program", "/nonexistent/op-ssh-sign")
        self.config("user.signingKey", PUBLIC)
        report = self.diagnose()
        self.assertEqual(report["problems"], ["signing program not found or not executable: /nonexistent/op-ssh-sign"])
        self.assertIsNone(report["agent"])

    def test_healthy_1password_setup_is_not_called_proof(self):
        self.config("gpg.format", "ssh")
        self.config("gpg.ssh.program", self.program("op-ssh-sign"))
        self.config("user.signingKey", PUBLIC)
        report = self.diagnose()
        self.assertEqual(report["problems"], [])
        self.assertTrue(any("1Password" in item for item in report["not_checked"]))

    def test_signer_is_never_run(self):
        marker = self.root / "ran"
        self.config("gpg.format", "ssh")
        self.config("gpg.ssh.program", self.program("op-ssh-sign", f"touch {marker}"))
        self.config("gpg.ssh.defaultKeyCommand", self.program("keycmd", f"touch {marker}"))
        self.diagnose()
        self.assertFalse(marker.exists())

    def test_local_override_is_reported(self):
        self.config("--global", "gpg.format", "ssh")
        self.config("gpg.format", "openpgp")
        self.assertTrue(any("gpg.format has different values in global then local" in p for p in self.diagnose()["problems"]))

    def test_agent_key_match(self):
        self.config("gpg.format", "ssh")
        self.config("gpg.ssh.program", self.program("signer"))
        self.config("user.signingKey", f"key::{PUBLIC}")
        report = self.diagnose(self.agent(f"256 {PRINT} person@example.test (ED25519)\n"))
        self.assertTrue(report["agent"]["holds_signing_key"])
        self.assertEqual(report["problems"], [])

    def test_agent_without_key_or_socket(self):
        self.config("gpg.format", "ssh")
        self.config("gpg.ssh.program", self.program("signer"))
        self.config("user.signingKey", PUBLIC)
        self.assertIn("SSH_AUTH_SOCK is not set", self.diagnose()["problems"][0])
        report = self.diagnose(self.agent("256 SHA256:other x (ED25519)\n"))
        self.assertIn("the agent does not hold the configured signing key", report["problems"])

    def test_missing_key_file(self):
        self.config("gpg.format", "ssh")
        self.config("gpg.ssh.program", self.program("signer"))
        self.config("user.signingKey", "~/none.pub")
        self.assertIn("user.signingKey names a file that does not exist", self.diagnose()["problems"])

    def test_public_key_file_needs_agent_unless_private_key_is_beside_it(self):
        self.config("gpg.format", "ssh")
        self.config("gpg.ssh.program", self.program("signer"))
        self.config("user.signingKey", str(self.root / "id.pub"))
        (self.root / "id.pub").write_text(PUBLIC)
        self.assertEqual(self.diagnose()["problems"], ["the key must come from the agent, but SSH_AUTH_SOCK is not set"])
        holds = self.agent(f"256 {PRINT} x (ED25519)\n")
        self.assertEqual(self.diagnose(holds)["problems"], [])

        def other(command, cwd=None):
            return (0, "256 SHA256:other x (ED25519)\n") if command[0] == "ssh-add" else ds.run(command, cwd)
        self.assertIn("the agent does not hold the configured signing key", self.diagnose(other)["problems"])
        (self.root / "id").write_text("private key placeholder")
        self.assertEqual(self.diagnose(other)["problems"], [])

    def test_output_never_contains_key_or_comment(self):
        self.config("gpg.format", "ssh")
        self.config("user.signingKey", PUBLIC)
        self.config("gpg.ssh.defaultKeyCommand", f"echo {PUBLIC}")
        report = self.diagnose(self.agent(f"256 {PRINT} person@example.test (ED25519)\n"))
        with contextlib.redirect_stdout(io.StringIO()) as out:
            ds.print_text(report)
        for text in (out.getvalue(), json.dumps(report)):
            self.assertNotIn(BLOB, text)
            self.assertNotIn("person@example.test", text)

    def test_openpgp_default(self):
        self.env["PATH"] = str(self.root)
        self.program("gpg")
        report = self.diagnose()
        self.assertEqual((report["format"], report["program"]["default"], report["problems"]), ("openpgp", True, []))
        self.assertTrue(any("GPG_TTY" in item for item in report["not_checked"]))
        (self.root / "gpg").unlink()
        self.assertEqual(self.diagnose()["problems"], ["signing program not found or not executable: gpg"])

    def test_not_a_repository(self):
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(ds.main([str(self.root)]), 2)
            self.assertEqual(ds.main([str(self.root / "missing")]), 2)


if __name__ == "__main__":
    unittest.main()
