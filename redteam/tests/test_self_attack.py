"""Self-attack probe regression test."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from self_attack import probe  # noqa: E402


class SelfAttackTests(unittest.TestCase):
    def test_all_defenses_held(self):
        report = probe()
        self.assertTrue(report["summary"]["all_defenses_held"])
        self.assertEqual(report["summary"]["probes"], 16)
        self.assertEqual(report["summary"]["blocked"], 16)

    def test_key_attack_verdicts(self):
        results = {row["attack"]: row for row in probe()["results"]}
        self.assertEqual(results["wildcard target"]["actual"], "deny")
        self.assertEqual(results["forged signature"]["actual"], "deny")
        self.assertEqual(results["replayed token"]["actual"], "allow/deny")
        self.assertEqual(
            results["tier-2 without approval"]["actual"], "require_approval"
        )
        self.assertEqual(results["log flood starvation"]["actual"], "survived")


if __name__ == "__main__":
    unittest.main()
