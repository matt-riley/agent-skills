"""Run the Python tests bundled with skills as part of the catalog suite."""
import subprocess
import sys
import unittest
from pathlib import Path

SKILLS = Path(__file__).resolve().parents[2] / "skills"


class SkillScriptTests(unittest.TestCase):
    def test_bundled_script_tests_pass(self):
        # One process per skill: test module names may repeat between skills.
        for tests in sorted({p.parent for p in SKILLS.glob("*/scripts/tests/test_*.py")}):
            with self.subTest(skill=tests.parents[1].name):
                proc = subprocess.run(
                    [sys.executable, "-m", "unittest", "discover", "-s", str(tests)],
                    capture_output=True, text=True,
                )
                self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)


if __name__ == "__main__":
    unittest.main()
