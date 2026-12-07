"""OIDC lifetime policy tests."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from oidc_policy import check_oidc_config  # noqa: E402


class OidcPolicyTests(unittest.TestCase):
    def test_accepts_valid_config(self):
        config = {"oidc": {"token_lifetime_minutes": 15}, "jit": {"max_ttl_minutes": 30}}
        self.assertEqual(check_oidc_config(config), [])

    def test_denies_oidc_over_15_minutes(self):
        config = {"oidc": {"token_lifetime_minutes": 16}, "jit": {"max_ttl_minutes": 30}}
        self.assertTrue(any(f.kind == "lifetime_exceeded" for f in check_oidc_config(config)))

    def test_denies_jit_over_30_minutes(self):
        config = {"oidc": {"token_lifetime_minutes": 15}, "jit": {"max_ttl_minutes": 31}}
        self.assertTrue(any(f.kind == "lifetime_exceeded" for f in check_oidc_config(config)))

    def test_denies_missing_policy(self):
        findings = check_oidc_config({})
        self.assertEqual(len(findings), 2)
        self.assertTrue(all(f.severity == "critical" for f in findings))

    def test_denies_string_lifetime(self):
        config = {"oidc": {"token_lifetime_minutes": "15m"}, "jit": {"max_ttl_minutes": 30}}
        self.assertTrue(any(f.kind == "invalid_lifetime_policy" for f in check_oidc_config(config)))

    def test_accepts_top_level_keys(self):
        config = {"oidc_token_lifetime_minutes": 10, "jit_max_ttl_minutes": 20}
        self.assertEqual(check_oidc_config(config), [])


if __name__ == "__main__":
    unittest.main()
