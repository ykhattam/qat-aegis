"""CI gate tests: S>=5 blocks, lower severities do not."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

AUDIT = Path(__file__).resolve().parents[1]
ROOT = AUDIT.parent
sys.path.insert(0, str(AUDIT))
sys.path.insert(0, str(ROOT / "identity"))

from findings import Finding  # noqa: E402
from ci_checks import check_paths, should_block  # noqa: E402


def high_entropy_token(length: int = 48) -> str:
    alphabet = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_"  # pragma: allowlist secret
    return "".join(alphabet[(i * 37 + 11) % len(alphabet)] for i in range(length))


class CIGateTests(unittest.TestCase):
    def test_critical_blocks(self):
        finding = Finding("f", 1, "kind", "critical", "detail")
        self.assertTrue(should_block([finding]))

    def test_high_does_not_block(self):
        finding = Finding("f", 1, "kind", "high", "detail")
        self.assertFalse(should_block([finding]))

    def test_empty_passes(self):
        self.assertFalse(should_block([]))

    def test_tree_with_secret_blocks(self):
        with tempfile.TemporaryDirectory() as tmp:
            Path(tmp, "app.py").write_text(f"value = {high_entropy_token()}\n")
            findings = check_paths(root=tmp)
            self.assertTrue(should_block(findings))

    def test_oidc_overrun_blocks(self):
        config = {"oidc": {"token_lifetime_minutes": 16}, "jit": {"max_ttl_minutes": 30}}
        self.assertTrue(should_block(check_paths(oidc_config=config)))

    def test_valid_config_passes(self):
        config = {"oidc": {"token_lifetime_minutes": 15}, "jit": {"max_ttl_minutes": 30}}
        self.assertFalse(should_block(check_paths(oidc_config=config)))


if __name__ == "__main__":
    unittest.main()
