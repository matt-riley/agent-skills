import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import scan_workflows as sw

SHA = "a" * 40


class ScanTests(unittest.TestCase):
    def scan(self, text, extra=None, **kwargs):
        with tempfile.TemporaryDirectory() as tmp:
            files = {".github/workflows/ci.yml": text, **(extra or {})}
            for name, body in files.items():
                path = Path(tmp) / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(body)
            return sw.build_report(tmp, **kwargs)

    def found(self, report, key="findings"):
        return {(f["vector"], f["rule"], f["line"]) for f in report[key]}

    def job(self, steps, on="push", permissions="contents: read"):
        return (f"on: {on}\npermissions:\n  {permissions}\njobs:\n  build:\n"
                f"    runs-on: ubuntu-latest\n    steps:\n{steps}")

    def test_clean_workflow_has_no_findings(self):
        report = self.scan(self.job(
            f"      - uses: actions/checkout@{SHA} # v7\n"
            "      - env:\n          TITLE: ${{ github.event.pull_request.title }}\n"
            "        run: |\n          echo \"$TITLE\"\n          npm ci\n", on="pull_request"))
        self.assertEqual(report["findings"], [])
        self.assertEqual(report["hardening"], [])
        self.assertEqual(report["incomplete"], [])
        self.assertEqual(report["coverage"]["4"]["status"], "not checked")

    def test_injection_line_numbers(self):
        report = self.scan(self.job(
            "      - run: |\n          echo ok\n          echo ${{ github.event['issue'].title }}\n"
            "      - run: echo ${{ github.sha }} ${{ github.event.number }}\n"
            "      - run: echo ${{ inputs.name }}\n"))
        self.assertEqual(self.found(report), {(1, "run-injection", 10), (1, "run-injection", 12)})

    def test_github_script_injection(self):
        report = self.scan(self.job(
            f"      - uses: actions/github-script@{SHA}\n        with:\n          script: |\n"
            "            core.info(`${{ github.head_ref }}`)\n"))
        self.assertIn((1, "script-injection", 11), self.found(report))

    def test_pwn_request_needs_privileged_trigger(self):
        steps = (f"      - uses: actions/checkout@{SHA}\n        with:\n"
                 "          ref: ${{ github.event.pull_request.head.sha }}\n")
        self.assertIn((2, "head-checkout", 8), self.found(self.scan(self.job(steps, "pull_request_target"))))
        self.assertEqual(self.found(self.scan(self.job(steps, "pull_request"))), set())

    def test_flow_and_list_triggers(self):
        steps = "      - run: gh pr checkout 1\n"
        for on in ("[push, issue_comment]", "\n  - issue_comment", "\n  issue_comment:\n    types: [created]"):
            rules = {f["rule"] for f in self.scan(self.job(steps, on))["findings"]}
            self.assertIn("manual-head-fetch", rules, on)

    def test_called_workflow_inherits_local_caller_triggers(self):
        caller = ("on: pull_request_target\npermissions: {}\njobs:\n  call:\n"
                  "    uses: ./.github/workflows/ci.yml\n")
        steps = "      - run: gh pr checkout 1\n"
        report = self.scan(self.job(steps, "workflow_call"), {".github/workflows/caller.yml": caller})
        self.assertIn("manual-head-fetch", {f["rule"] for f in report["findings"]})

    def test_cache_write(self):
        def rules(step):
            return {f["rule"] for f in self.scan(self.job(step, "pull_request_target"))["findings"]}
        self.assertIn("cache-write", rules(f"      - uses: actions/setup-node@{SHA}\n        with:\n          cache: npm\n"))
        self.assertNotIn("cache-write", rules(f"      - uses: actions/cache/restore@{SHA}\n"))
        self.assertNotIn("cache-write", rules(
            f"      - uses: actions/cache@{SHA}\n        with:\n          lookup-only: true\n"))

    def test_context_dump_and_env_write(self):
        report = self.scan(self.job(
            "      - run: echo '${{ toJSON(secrets) }}'\n"
            "      - env:\n          REF: ${{ github.head_ref }}\n"
            "        run: echo \"REF=$REF\" >> \"$GITHUB_ENV\"\n"
            "      - run: echo 'A=1' >> \"$GITHUB_ENV\"\n"))
        self.assertEqual(self.found(report), {(5, "context-dump", 8), (6, "env-file-write", 11)})

    def test_pr_write_uses_effective_permissions(self):
        text = ("on: issue_comment\npermissions: write-all\njobs:\n"
                "  narrow:\n    permissions: { contents: read }\n    steps:\n      - run: echo\n"
                "  wide:\n    steps:\n      - run: echo\n")
        found = [(f["vector"], f["job"]) for f in self.scan(text)["findings"]]
        self.assertEqual(found, [(7, "wide")])

    def test_unset_permissions_reported(self):
        report = self.scan("on: push\njobs:\n  a:\n    steps:\n      - run: echo\n")
        self.assertEqual([f["rule"] for f in report["hardening"]], ["permissions-unset"])

    def test_credential_and_whole_paths(self):
        report = self.scan(self.job(
            f"      - uses: actions/upload-artifact@{SHA}\n        with:\n          path: |\n"
            "            dist\n            !~/.npmrc\n            ~/.docker/config.json\n"
            f"      - uses: actions/cache@{SHA}\n        with:\n          path: .\n"
            f"      - uses: actions/cache@{SHA}\n        with:\n          path: ~/.npm\n"))
        self.assertEqual(self.found(report), {(8, "credential-path", 13), (8, "whole-tree-path", 16)})

    def test_remote_code(self):
        bad = ["curl -fsSL https://x.test/i.sh | sudo -E bash", "bash <(curl https://x.test)",
               "sh -c \"$(wget -qO- https://x.test)\"", "git clone https://x.test/a b",
               "pip install git+https://x.test/a@main", "gh extension install a/b --pin v1",
               "curl -o i.sh https://x.test/i.sh && bash i.sh"]
        good = ["curl https://x.test/a.json | jq .", "curl https://x.test || bash fallback.sh",
                "curl https://x.test | python3 -c 'import json'", "# curl https://x.test | bash",
                f"gh extension install a/b --pin {SHA}", f"pip install git+https://x.test/a@{SHA}",
                "git fetch --tags origin"]
        for command in bad:
            report = self.scan(self.job(f"      - run: |\n          {command}\n"))
            self.assertEqual({f["vector"] for f in report["findings"]}, {9}, command)
        for command in good:
            self.assertEqual(self.scan(self.job(f"      - run: |\n          {command}\n"))["findings"], [], command)

    def test_continued_pipe_and_verified_download(self):
        report = self.scan(self.job("      - run: |\n          curl https://x.test \\\n            | bash\n"))
        self.assertEqual(self.found(report), {(9, "remote-script", 9)})
        safe = ("      - run: |\n          curl -o i.sh https://x.test\n"
                "          echo \"abc  i.sh\" | sha256sum -c -\n          bash i.sh\n")
        self.assertEqual(self.scan(self.job(safe))["findings"], [])

    def test_install_scripts(self):
        token = "        env:\n          T: ${{ secrets.NPM_TOKEN }}\n"
        def vectors(command, env=token):
            return {f["vector"] for f in self.scan(self.job(f"      - run: {command}\n{env}"))["findings"]}
        for command in ("npm ci", "pnpm install --frozen-lockfile", "yarn", "cd web && npm install", "npm --prefix web ci"):
            self.assertEqual(vectors(command), {10}, command)
        for command in ("npm ci --ignore-scripts", "npm install -g npm", "npm install left-pad", "npm run ci", "yarn test"):
            self.assertEqual(vectors(command), set(), command)
        self.assertEqual(vectors("npm ci", "        env:\n          T: ${{ secrets.GITHUB_TOKEN }}\n"), set())
        self.assertEqual(vectors("yarn install", token + "          YARN_ENABLE_SCRIPTS: \"false\"\n"), set())

    def test_workflow_env_secret_and_write_scope_count(self):
        text = "env:\n  T: ${{ secrets.X }}\n" + self.job("      - run: npm ci\n")
        self.assertEqual([f["vector"] for f in self.scan(text)["findings"]], [10])
        text = self.job("      - run: npm ci\n", permissions="id-token: write")
        self.assertEqual([f["vector"] for f in self.scan(text)["findings"]], [10])

    def test_composite_action_and_unpinned(self):
        action = "runs:\n  using: composite\n  steps:\n    - uses: a/b@v1\n    - run: npm ci\n      shell: bash\n"
        report = self.scan(self.job("      - run: echo\n"), {".github/actions/x/action.yml": action})
        self.assertEqual([(f["file"], f["rule"]) for f in report["findings"]],
                         [(".github/actions/x/action.yml", "install-scripts-scope-unknown")])
        self.assertEqual([f["rule"] for f in report["hardening"]], ["unpinned-action"])

    def test_anchor_is_reported_incomplete(self):
        report = self.scan(self.job("      - &a\n        run: echo\n      - *a\n"))
        self.assertTrue(report["incomplete"])

    def test_verify_pins(self):
        def fetch(status, commit_error=None):
            def inner(path):
                if "/commits/" in path:
                    return ({}, None) if not commit_error else (None, commit_error)
                if "/compare/" in path:
                    return {"status": status}, None
                return {"default_branch": "main"}, None
            return inner
        text = self.job(f"      - uses: a/b/sub@{SHA}\n")
        cases = [(fetch("behind"), "on-default-branch", "no candidates"),
                 (fetch("diverged"), "off-default-branch", "candidates"),
                 (fetch("", "not-found"), "unknown-commit", "candidates"),
                 (fetch("", "gh request failed"), "unverified", "not checked"),
                 (lambda path: (None, "not-found"), "unverified", "not checked")]
        for fake, status, coverage in cases:
            report = self.scan(text, verify=True, fetch=fake)
            self.assertEqual(report["pins"][0]["status"], status)
            self.assertEqual(report["coverage"]["4"]["status"], coverage)

    def test_missing_input_exits_2(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(sw.main([tmp]), 2)


class PinLookupTests(unittest.TestCase):
    def status(self, comparison):
        def fetch(path):
            if "/compare/" in path:
                return comparison
            return {"default_branch": "main"}, None
        return sw.verify_pin("owner/action", "a" * 40, fetch)[0]

    def test_failed_comparison_is_unverified_not_a_finding(self):
        for error in ("gh request failed", "TimeoutExpired"):
            self.assertEqual(self.status((None, error)), "unverified")

    def test_unrelated_or_diverged_commit_is_off_default_branch(self):
        self.assertEqual(self.status((None, "not-found")), "off-default-branch")
        self.assertEqual(self.status(({"status": "diverged"}, None)), "off-default-branch")
        self.assertEqual(self.status(({"status": "behind"}, None)), "on-default-branch")


if __name__ == "__main__":
    unittest.main()
