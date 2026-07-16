"""Unit tests for write_status_evidence and discovery-only reports."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "bug-reproducer" / "scripts"))

import generate_report  # noqa: E402
import write_status_evidence  # noqa: E402

SCRIPT = (
    Path(__file__).resolve().parents[1]
    / "bug-reproducer"
    / "scripts"
    / "write_status_evidence.py"
)


class WriteStatusEvidenceTests(unittest.TestCase):
    def test_build_evidence_reproduced_empty_after(self):
        before = {
            "command": ["python3", "-m", "unittest"],
            "exit_code": 1,
            "timed_out": False,
            "stdout": "",
            "stderr": "fail",
        }
        evidence = write_status_evidence.build_evidence(
            "REPRODUCED",
            "Focused test failed for the predicted off-by-one.",
            "confirmed",
            "not-run",
            before,
            {},
        )
        self.assertEqual(evidence["schema_version"], 1)
        self.assertEqual(evidence["status"], "REPRODUCED")
        self.assertEqual(evidence["after"], {})
        self.assertTrue(evidence["same_command"])

    def test_cli_round_trip(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "evidence.json"
            completed = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    "--status",
                    "NO_BUG_PROVEN",
                    "--reason",
                    "No candidate survived ranking.",
                    "--output",
                    str(out),
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(completed.returncode, 0, completed.stderr)
            data = json.loads(out.read_text(encoding="utf-8"))
            self.assertEqual(data["status"], "NO_BUG_PROVEN")
            self.assertEqual(data["before"], {})
            self.assertEqual(data["after"], {})


class DiscoveryReportTests(unittest.TestCase):
    def test_reproduced_empty_after_renders(self):
        evidence = {
            "schema_version": 1,
            "status": "REPRODUCED",
            "reason": "Focused test failed for the predicted off-by-one.",
            "reproduction": "confirmed",
            "full_suite": "not-run",
            "same_command": True,
            "before": {
                "command": ["python3", "-m", "unittest"],
                "exit_code": 1,
                "timed_out": False,
                "duration_ms": 5,
                "stdout": "",
                "stderr": "AssertionError: expected first page",
            },
            "after": {},
        }
        context = {
            "title": "Pagination bug",
            "project": "Example",
            "mode": "reproduce-only",
            "original_report": "page one skips items",
            "expected": "first five",
            "actual": "starts at six",
        }
        report = generate_report.build_report(evidence, context)
        self.assertIn("REPRODUCED", report)
        self.assertIn("Bug reproduced", report)
        self.assertIn("AssertionError: expected first page", report)
        self.assertIn("Not supplied", report)  # empty after exit code cell fallback


if __name__ == "__main__":
    unittest.main()
