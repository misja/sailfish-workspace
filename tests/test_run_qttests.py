import os
from pathlib import Path
import subprocess
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "tools" / "run-qttests.sh"
SUITE = """#!/bin/sh
if [ "$1" = -functions ]; then printf '%b' "{names}"; exit 0; fi
if [ "$1" = bad ]; then echo "Totals: 2 passed, 1 failed, 0 skipped"; exit 1; fi
if [ "$1" = crash ]; then exit 139; fi
echo "Totals: 4 passed, 0 failed, 1 skipped"
"""


class RunQtTests(unittest.TestCase):
    def run_suites(self, *whole, **suites):
        with tempfile.TemporaryDirectory() as directory:
            for name, functions in suites.items():
                path = Path(directory, name, "tst_" + name)
                path.parent.mkdir()
                names = "".join(f"{item}()\\n" for item in functions)
                path.write_text(SUITE.replace("{names}", names))
                path.chmod(0o755)
            env = dict(os.environ, TMPDIR=directory)
            return subprocess.run([SCRIPT, directory, "2", *whole], env=env, text=True,
                                  stdout=subprocess.PIPE, stderr=subprocess.STDOUT)

    def test_counts_all_suites(self):
        result = self.run_suites(one=["a", "b"], two=["c"])
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("3 runs, 3 reports: 6 passed, 0 failed, 3 skipped", result.stdout)

    def test_named_suite_runs_whole(self):
        # "bad" fails only when it runs on its own.
        result = self.run_suites("two", one=["a"], two=["b", "bad"])
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("2 runs, 2 reports: 4 passed, 0 failed, 2 skipped", result.stdout)

    def test_failure_is_named(self):
        result = self.run_suites(one=["a", "bad"])
        self.assertEqual(result.returncode, 1)
        self.assertIn("FAILED: tst_one bad", result.stdout)

    def test_crash_without_report_fails(self):
        result = self.run_suites(one=["a", "crash"])
        self.assertEqual(result.returncode, 1)
        self.assertIn("2 runs, 1 reports", result.stdout)

    def test_suite_without_functions_fails(self):
        result = self.run_suites(one=["a"], two=[])
        self.assertEqual(result.returncode, 1)
        self.assertIn("No test functions listed", result.stdout)

    def test_empty_directory_fails(self):
        self.assertEqual(self.run_suites().returncode, 1)


if __name__ == "__main__":
    unittest.main()
