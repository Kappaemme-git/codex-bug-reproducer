"""Unit tests for capture_command redaction helpers."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "bug-reproducer" / "scripts"))

import capture_command  # noqa: E402

SCRIPT = Path(__file__).resolve().parents[1] / "bug-reproducer" / "scripts" / "capture_command.py"


class RedactTests(unittest.TestCase):
    def test_bearer_token_redacted(self):
        raw = "Authorization: Bearer super-secret-token-value"
        result, did_redact = capture_command.redact(raw)
        self.assertTrue(did_redact)
        self.assertIn("Authorization: Bearer [REDACTED]", result)
        self.assertNotIn("super-secret-token-value", result)

    def test_api_key_redacted(self):
        raw = "api_key=abc123secretvalue"
        result, did_redact = capture_command.redact(raw)
        self.assertTrue(did_redact)
        self.assertIn("api_key=[REDACTED]", result)
        self.assertNotIn("abc123secretvalue", result)

    def test_output_truncation(self):
        long_text = "x" * 2000
        cleaned, truncated, did_redact = capture_command.limit_output(long_text, maximum=500)
        self.assertTrue(truncated)
        self.assertFalse(did_redact)
        self.assertIn("... [output truncated] ...", cleaned)
        self.assertLess(len(cleaned), 2000)

    def test_sk_keys_redacted(self):
        raw = "token sk-abcdefghijklmnopqrstuvwxyz012345"
        result, did_redact = capture_command.redact(raw)
        self.assertTrue(did_redact)
        self.assertIn("[REDACTED]", result)
        self.assertNotIn("sk-abcdefghijklmnopqrstuvwxyz012345", result)

    def test_sk_proj_keys_redacted(self):
        raw = "key sk-proj-abcdefghijklmnopqrstuvwxyz_012345"
        result, did_redact = capture_command.redact(raw)
        self.assertTrue(did_redact)
        self.assertNotIn("sk-proj-abcdefghijklmnopqrstuvwxyz_012345", result)

    def test_aws_access_key_redacted(self):
        raw = "aws AKIAIOSFODNN7EXAMPLE"
        result, did_redact = capture_command.redact(raw)
        self.assertTrue(did_redact)
        self.assertNotIn("AKIAIOSFODNN7EXAMPLE", result)

    def test_slack_token_redacted(self):
        raw = "slack xoxb-1234567890-abcdefghij"
        result, did_redact = capture_command.redact(raw)
        self.assertTrue(did_redact)
        self.assertNotIn("xoxb-1234567890-abcdefghij", result)

    def test_private_key_header_redacted(self):
        raw = "-----BEGIN RSA PRIVATE KEY-----\nMIIE..."
        result, did_redact = capture_command.redact(raw)
        self.assertTrue(did_redact)
        self.assertIn("[REDACTED]", result)
        self.assertNotIn("BEGIN RSA PRIVATE KEY", result)

    def test_clean_output_no_redaction_flag(self):
        result, did_redact = capture_command.redact("hello world")
        self.assertEqual(result, "hello world")
        self.assertFalse(did_redact)

    def test_capture_secrets_redacted_false_for_clean_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "clean.json"
            completed = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    "--label",
                    "clean",
                    "--output",
                    str(output),
                    "--",
                    sys.executable,
                    "-c",
                    "print('hello')",
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(completed.returncode, 0, completed.stderr)
            data = json.loads(output.read_text(encoding="utf-8"))
            self.assertFalse(data["secrets_redacted"])
            self.assertIn("hello", data["stdout"])


if __name__ == "__main__":
    unittest.main()
