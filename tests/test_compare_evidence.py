"""Unit tests for compare_evidence.classify."""

from __future__ import annotations

import subprocess
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "bug-reproducer" / "scripts"))

import compare_evidence  # noqa: E402

SCRIPT = Path(__file__).resolve().parents[1] / "bug-reproducer" / "scripts" / "compare_evidence.py"


def capture(
    command=None,
    exit_code=1,
    timed_out=False,
    stdout="",
    stderr="",
):
    if command is None:
        command = ["npm", "test", "--", "path/to/regression.test.ts"]
    return {
        "command": command,
        "exit_code": exit_code,
        "timed_out": timed_out,
        "stdout": stdout,
        "stderr": stderr,
    }


class ClassifyTests(unittest.TestCase):
    def test_command_mismatch(self):
        before = capture(command=["npm", "test", "--", "a.test.ts"], exit_code=1)
        after = capture(command=["npm", "test", "--", "b.test.ts"], exit_code=0)
        status, reason = compare_evidence.classify(
            before, after, "confirmed", "passed"
        )
        self.assertEqual(status, "INCONCLUSIVE")
        self.assertIn("exact same targeted command", reason)
        self.assertIn("a.test.ts", reason)
        self.assertIn("b.test.ts", reason)
        self.assertIn("before=", reason)
        self.assertIn("after=", reason)

    def test_before_pass(self):
        before = capture(exit_code=0)
        after = capture(exit_code=0)
        status, reason = compare_evidence.classify(
            before, after, "confirmed", "passed"
        )
        self.assertEqual(status, "NOT_REPRODUCED")
        self.assertIn("passed before", reason)

    def test_unconfirmed_fail_to_pass(self):
        before = capture(exit_code=1)
        after = capture(exit_code=0)
        status, reason = compare_evidence.classify(
            before, after, "unconfirmed", "passed"
        )
        self.assertEqual(status, "INCONCLUSIVE")
        self.assertIn("not confirmed", reason)

    def test_still_failing(self):
        before = capture(exit_code=1)
        after = capture(exit_code=1)
        status, reason = compare_evidence.classify(
            before, after, "confirmed", "passed"
        )
        self.assertEqual(status, "STILL_FAILING")
        self.assertIn("still fails", reason)

    def test_fix_regression(self):
        before = capture(exit_code=1)
        after = capture(exit_code=0)
        status, reason = compare_evidence.classify(
            before, after, "confirmed", "failed"
        )
        self.assertEqual(status, "FIX_REGRESSION")
        self.assertIn("broader relevant checks fail", reason)

    def test_fix_unverified(self):
        before = capture(exit_code=1)
        after = capture(exit_code=0)
        status, reason = compare_evidence.classify(
            before, after, "confirmed", "not-run"
        )
        self.assertEqual(status, "FIX_UNVERIFIED")
        self.assertIn("not run", reason)

    def test_fix_proven(self):
        before = capture(exit_code=1)
        after = capture(exit_code=0)
        status, reason = compare_evidence.classify(
            before, after, "confirmed", "passed"
        )
        self.assertEqual(status, "FIX_PROVEN")
        self.assertIn("failing to passing", reason)

    def test_before_timeout(self):
        before = capture(exit_code=None, timed_out=True)
        after = capture(exit_code=0)
        status, reason = compare_evidence.classify(
            before, after, "confirmed", "passed"
        )
        self.assertEqual(status, "INCONCLUSIVE")
        self.assertIn("timed out", reason)


class CliRequiredFlagTests(unittest.TestCase):
    def test_missing_reproduction_flag_fails(self):
        completed = subprocess.run(
            [
                sys.executable,
                str(SCRIPT),
                "before.json",
                "after.json",
                "out.json",
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertNotEqual(completed.returncode, 0)
        combined = (completed.stderr or "") + (completed.stdout or "")
        self.assertIn("--reproduction", combined)


if __name__ == "__main__":
    unittest.main()
