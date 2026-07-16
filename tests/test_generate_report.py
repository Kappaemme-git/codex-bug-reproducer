"""Unit tests for generate_report.build_report."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "bug-reproducer" / "scripts"))

import generate_report  # noqa: E402


class BuildReportTests(unittest.TestCase):
    def test_fix_proven_report_includes_status_and_fields(self):
        evidence = {
            "status": "FIX_PROVEN",
            "reason": "The same reproducer changed from failing to passing.",
            "same_command": True,
            "full_suite": "passed",
            "before": {
                "command": ["npm", "test"],
                "exit_code": 1,
                "timed_out": False,
                "duration_ms": 12.5,
                "stdout": "",
                "stderr": "Expected 5, got 6",
            },
            "after": {
                "command": ["npm", "test"],
                "exit_code": 0,
                "timed_out": False,
                "duration_ms": 10.0,
                "stdout": "ok",
                "stderr": "",
            },
        }
        context = {
            "title": "Page one skips the first results",
            "project": "Example",
            "generated_at": "2026-07-15",
            "mode": "hunt-and-prove",
            "original_report": "Pagination off-by-one",
            "environment": "Python 3",
            "expected": "first five items",
            "actual": "starts at item six",
            "candidates": [
                {
                    "candidate": "Page one skips the first results",
                    "location": "/abs/pagination.py:2",
                    "contract": "one-based pages",
                    "trigger": "paginate(items, page=1)",
                    "confidence": "high",
                    "outcome": "REPRODUCED",
                }
            ],
            "reproduction": "Focused unit test",
            "failure_signal": "Expected [1,2,3,4,5]",
            "root_cause": "offset treated page as zero-based",
            "fix_summary": "Use (page - 1) * per_page",
            "why_causal": "offset controls first index",
            "checks": [{"name": "Regression", "status": "passed", "detail": "red then green"}],
            "reproduce": ["python3 -m unittest -v test_pagination.py"],
        }
        report = generate_report.build_report(evidence, context)
        self.assertIn("# Bug Reproducer", report)
        self.assertIn("FIX_PROVEN", report)
        self.assertIn("Bug reproduced and fix proven", report)
        self.assertIn("Page one skips the first results", report)
        self.assertIn("/abs/pagination.py:2", report)
        self.assertIn("Expected 5, got 6", report)

    def test_cell_escapes_pipes(self):
        self.assertEqual(generate_report.cell("a|b"), "a\\|b")

    def test_missing_candidates_still_valid_markdown(self):
        evidence = {
            "status": "NO_BUG_PROVEN",
            "reason": "No candidate survived ranking.",
            "same_command": True,
            "full_suite": "not-run",
            "before": {},
            "after": {},
        }
        context = {
            "title": "Discovery only",
            "project": "Example",
            "mode": "hunt-and-prove",
            "original_report": "No bug supplied",
        }
        report = generate_report.build_report(evidence, context)
        self.assertIn("NO_BUG_PROVEN", report)
        self.assertIn("| # | Candidate |", report)
        self.assertIn("NO_BUG_PROVEN", report)
        self.assertTrue(report.startswith("# Bug Reproducer"))


if __name__ == "__main__":
    unittest.main()
