"""Secret scanner tests. Secrets are generated at runtime, never hard-coded."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scanner import scan_files, scan_text, shannon_entropy  # noqa: E402


def high_entropy_token(length: int = 48) -> str:
    alphabet = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_"  # pragma: allowlist secret
    return "".join(alphabet[(i * 37 + 11) % len(alphabet)] for i in range(length))


class ScannerTests(unittest.TestCase):
    def test_catches_aws_access_key(self):
        key = "AKIA" + "A" * 16
        findings = scan_text(f"token = {key}\n")
        self.assertTrue(any(f.kind == "aws_access_key_id" for f in findings))

    def test_catches_high_entropy_string(self):
        secret = high_entropy_token()
        findings = scan_text(f"value = {secret}\n")
        self.assertTrue(any(f.kind == "high_entropy_string" for f in findings))

    def test_secret_value_is_never_in_finding(self):
        secret = high_entropy_token()
        findings = scan_text(f"value = {secret}\n")
        self.assertTrue(findings)
        self.assertNotIn(secret, "\n".join(str(f) for f in findings))

    def test_ignores_placeholders(self):
        findings = scan_text("api_key = EXAMPLE_PLACEHOLDER_00000000000000000000\n")
        self.assertEqual(findings, [])

    def test_ignores_allowlist_pragma(self):
        secret = high_entropy_token()
        text = f"value = {secret}  # pragma: allowlist secret\n"
        self.assertEqual(scan_text(text), [])

    def test_catches_secret_assignment(self):
        value = high_entropy_token(20)
        findings = scan_text(f'api_key = "{value}"\n')
        self.assertTrue(any(f.kind == "secret_assignment" for f in findings))

    def test_scan_files_reports_path(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "app.py"
            path.write_text(f"value = {high_entropy_token()}\n")
            findings = scan_files([path])
            self.assertTrue(findings)
            self.assertEqual(findings[0].path, str(path))

    def test_shannon_entropy_basics(self):
        self.assertEqual(shannon_entropy("aaaa"), 0.0)
        self.assertGreater(shannon_entropy(high_entropy_token()), 4.2)


if __name__ == "__main__":
    unittest.main()
