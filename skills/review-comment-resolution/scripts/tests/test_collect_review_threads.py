import contextlib
import io
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import collect_review_threads as crt

URL = "https://github.com/o/r/pull/7"


def connection(nodes, cursor=None):
    return {"pageInfo": {"hasNextPage": bool(cursor), "endCursor": cursor}, "nodes": nodes}


def comment(body, **extra):
    return {"author": {"login": "ann"}, "body": body, "url": "u", "createdAt": "t", **extra}


def thread(name, resolved=False, comments=None):
    return {"id": name, "isResolved": resolved, "isOutdated": False, "path": "a.py", "line": None,
            "originalLine": 3, "comments": comments or connection([comment(name)])}


class FakeGh:
    def __init__(self, pages, heads=("abc",)):
        self.pages, self.heads, self.calls = pages, list(heads), []

    def __call__(self, command):
        self.calls.append(command)
        fields = dict(arg.split("=", 1) for arg in command if "=" in arg)
        query, cursor = fields["query"], fields.get("cursor")
        if "node(id" in query:
            return json.dumps({"data": {"node": {"comments": self.pages[(fields["id"], cursor)]}}})
        name = next(f for f in crt.FIELDS if f" {f}(first" in query.split("isDraft")[1].split("nodes")[0])
        head = self.heads.pop(0) if len(self.heads) > 1 else self.heads[0]
        pull = dict.fromkeys(crt.HEADER.split(), "x")
        pull.update(headRefOid=head, **{name: self.pages.get((name, cursor), connection([]))})
        return json.dumps({"data": {"repository": {"pullRequest": pull}}})


class CollectTests(unittest.TestCase):
    def test_follows_every_page_and_filters_resolved(self):
        gh = FakeGh({
            ("reviewThreads", None): connection([thread("T1"), thread("T2", True)], "c1"),
            ("reviewThreads", "c1"): connection([thread("T3", comments=connection([comment("a")], "k1"))]),
            ("T3", "k1"): connection([comment("b")], "k2"),
            ("T3", "k2"): connection([comment("c")]),
            ("reviews", None): connection([comment("", state="APPROVED"), comment("", state="CHANGES_REQUESTED")]),
            ("comments", None): connection([comment("hi", author=None)]),
        })
        report = crt.collect(URL, runner=gh)
        self.assertEqual([t["id"] for t in report["threads"]], ["T1", "T3"])
        self.assertEqual(report["thread_total"], 3)
        self.assertEqual([c["body"] for c in report["threads"][1]["comments"]], ["a", "b", "c"])
        self.assertEqual(report["threads"][0]["line"], 3)
        self.assertEqual([r["state"] for r in report["reviews"]], ["CHANGES_REQUESTED"])
        self.assertEqual(report["conversation"][0]["author"], "ghost")
        self.assertEqual(len(crt.collect(URL, True, FakeGh(gh.pages))["threads"]), 3)

    def test_only_read_queries_are_sent(self):
        gh = FakeGh({})
        crt.collect(URL, runner=gh)
        for command in gh.calls:
            self.assertEqual(command[:3], ["gh", "api", "graphql"])
            self.assertNotIn("mutation", " ".join(command))

    def test_moved_head_is_an_error(self):
        with self.assertRaisesRegex(crt.CollectError, "moved"):
            crt.collect(URL, runner=FakeGh({}, heads=("abc", "def")))

    def test_stuck_cursor_is_an_error(self):
        gh = FakeGh({("reviewThreads", None): connection([], "c"), ("reviewThreads", "c"): connection([], "c")})
        with self.assertRaisesRegex(crt.CollectError, "advance"):
            crt.collect(URL, runner=gh)

    def test_graphql_errors_and_missing_pr(self):
        with self.assertRaises(crt.CollectError):
            crt.collect(URL, runner=lambda c: json.dumps({"errors": [{"message": "no"}], "data": {}}))
        with self.assertRaisesRegex(crt.CollectError, "not found"):
            crt.collect(URL, runner=lambda c: json.dumps({"data": {"repository": {"pullRequest": None}}}))
        with self.assertRaisesRegex(crt.CollectError, "not a pull request"):
            crt.collect("https://github.com/o/r/issues/7", runner=None)

    def test_local_state(self):
        answers = {"rev-parse": "abc\n", "branch": "topic\n", "status": " M a\n?? b\n"}
        state = crt.local_state("abc", lambda c: answers[c[1]])
        self.assertEqual(state, {"branch": "topic", "head": "abc", "matches_pr_head": True, "changed_files": 2})

        def fail(command):
            raise crt.CollectError("not a repo")
        self.assertIn("error", crt.local_state("abc", fail))

    def test_option_like_pr_is_rejected(self):
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as caught:
            crt.main(["--", "--web"])
        self.assertEqual(caught.exception.code, 2)

    def test_missing_program(self):
        with self.assertRaises(crt.CollectError):
            crt.run(["definitely-not-a-program"])


if __name__ == "__main__":
    unittest.main()
