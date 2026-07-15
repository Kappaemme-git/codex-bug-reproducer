"""Unit tests for capture_command redaction helpers."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "bug-reproducer" / "scripts"))

import capture_command  # noqa: E402


class RedactTests(unittest.TestCase):
    def test_bearer_token_redacted(self):
        raw = "Authorization: Bearer super-secret-token-value"
        result = capture_command.redact(raw)
        self.assertIn("Authorization: Bearer [REDACTED]", result)
        self.assertNotIn("super-secret-token-value", result)

    def test_api_key_redacted(self):
        raw = "api_key=abc123secretvalue"
        result = capture_command.redact(raw)
        self.assertIn("api_key=[REDACTED]", result)
        self.assertNotIn("abc123secretvalue", result)

    def test_output_truncation(self):
        long_text = "x" * 2000
        cleaned, truncated = capture_command.limit_output(long_text, maximum=500)
        self.assertTrue(truncated)
        self.assertIn("... [output truncated] ...", cleaned)
        # head + marker + tail should be around max length with marker overhead
        self.assertLess(len(cleaned), 2000)

    def test_sk_keys_not_redacted_yet(self):
        # Document current gap: sk- keys are not redacted until plan 005.
        raw = "token sk-abcdefghijklmnopqrstuvwxyz012345"
        result = capture_command.redact(raw)
        self.assertIn("sk-abcdefghijklmnopqrstuvwxyz012345", result)


if __name__ == "__main__":
    unittest.main()
