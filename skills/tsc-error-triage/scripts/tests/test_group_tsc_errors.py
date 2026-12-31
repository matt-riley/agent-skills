import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import group_tsc_errors as gte

SAMPLE = """src/use.ts(8,12): error TS2345: Argument of type 'string' is not assignable to parameter of type 'number'.
src/use.ts(9,12): error TS2345: Argument of type 'string' is not assignable to parameter of type 'number'.
  Type 'string' is not assignable to type 'number'.
src/other.ts(1,1): error TS2345: Argument of type 'string' is not assignable to parameter of type 'number'.
src/index.ts(3,1): error TS2305: Module '"./api"' has no exported member 'makeId'.
"""


class GroupTests(unittest.TestCase):
    def run_cli(self, text, *args, before=None):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "out.txt"
            path.write_text(text)
            extra = []
            if before is not None:
                old = Path(tmp) / "before.txt"
                old.write_text(before)
                extra = ["--before", str(old)]
            with contextlib.redirect_stdout(io.StringIO()) as out, contextlib.redirect_stderr(io.StringIO()):
                code = gte.main([str(path), "--json", *extra, *args])
        return code, json.loads(out.getvalue()) if out.getvalue() else None

    def test_shared_cause_is_listed_before_larger_leaf_group(self):
        code, report = self.run_cli(SAMPLE)
        self.assertEqual(code, 1)
        self.assertEqual(report["total"], 4)
        self.assertEqual([(g["tier"], g["code"], g["count"]) for g in report["groups"]],
                         [("module", "TS2305", 1), ("leaf", "TS2345", 3)])
        self.assertEqual(report["groups"][0]["name"], "./api")
        self.assertEqual(report["unrecognised_lines"], 0)

    def test_pretty_colour_and_windows_paths(self):
        text = ("\x1b[96msrc/a.ts\x1b[0m:\x1b[93m4\x1b[0m:\x1b[93m2\x1b[0m - \x1b[91merror\x1b[0m\x1b[90m TS2322: \x1b[0mbad\n"
                "C:\\a (b)\\x.ts(1,2): error TS1005: ';' expected.\nFound 2 errors in 2 files.\n")
        items, unknown = gte.parse(text)
        self.assertEqual([(i["file"], i["line"]) for i in items], [("src/a.ts", 4), ("C:\\a (b)\\x.ts", 1)])
        self.assertEqual(unknown, 0)

    def test_pretty_code_frames_and_summary_table_are_expected(self):
        text = ("\x1b[96msrc/a.ts\x1b[0m:\x1b[93m10\x1b[0m:\x1b[93m7\x1b[0m - \x1b[91merror\x1b[0m\x1b[90m TS2322: \x1b[0mbad\n\n"
                "\x1b[7m10\x1b[0m const x = makeId();\n\x1b[7m  \x1b[0m \x1b[91m      ~\x1b[0m\n"
                "\x1b[7m...\x1b[0m \n\x1b[7m14\x1b[0m \n\nFound 2 errors in 2 files.\n\n"
                "Errors  Files\n     1  src/a.ts:10\n     1  src/b.ts:2\n")
        items, unknown = gte.parse(text)
        self.assertEqual((len(items), unknown), (1, 0))
        self.assertEqual(gte.parse("npm warn something\n")[1], 1)

    def test_global_error_is_config(self):
        _, report = self.run_cli("error TS5023: Unknown compiler option 'x'.\n" + SAMPLE)
        self.assertEqual(report["groups"][0]["tier"], "config")

    def test_duplicates_are_counted_once(self):
        self.assertEqual(self.run_cli(SAMPLE + SAMPLE)[1]["total"], 4)

    def test_empty_input_and_unrecognised_input(self):
        self.assertEqual(self.run_cli("")[0], 0)
        self.assertEqual(self.run_cli("sh: tsc: command not found\n"), (2, None))

    def test_missing_file(self):
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(gte.main(["/nonexistent/out.txt"]), 2)

    def test_compare_ignores_line_numbers(self):
        after = ("src/use.ts(80,12): error TS2345: Argument of type 'string' is not assignable to parameter of type 'number'.\n"
                 "src/new.ts(1,1): error TS2322: Type 'a' is not assignable to type 'b'.\n")
        change = self.run_cli(after, before=SAMPLE)[1]["change"]
        self.assertEqual(sum(r["count"] for r in change["resolved"]), 3)
        self.assertEqual([r["file"] for r in change["new"]], ["src/new.ts"])
        self.assertEqual(change["new_codes"], ["TS2322"])

    def test_text_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "out.txt"
            path.write_text(SAMPLE)
            with contextlib.redirect_stdout(io.StringIO()) as out:
                gte.main([str(path), "--top", "1"])
        self.assertIn("1 more groups", out.getvalue())


if __name__ == "__main__":
    unittest.main()
