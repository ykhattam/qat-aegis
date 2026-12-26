"""End-to-end Personal Lab runtime tests."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

RUNTIME = Path(__file__).resolve().parents[1]
ROOT = RUNTIME.parent
sys.path.insert(0, str(RUNTIME))
sys.path.insert(0, str(ROOT / "audit"))

from evidence import verify_bundle  # noqa: E402
from loop import run  # noqa: E402

NOW = 1_800_000_000.0


def event(index: int, action: str = "revoke_session") -> dict:
    return {
        "source": "host-1",
        "action": action,
        "target": f"sess-{index}",
        "criticality_cloud": "high",
        "criticality_identity": "high",
        "message": f"mail alice@example.com about {index}",
    }


class RuntimeLoopTests(unittest.TestCase):
    def test_tier1_allowed_tier2_requires_approval(self):
        with tempfile.TemporaryDirectory() as tmp:
            summary = run([event(1), event(2, "host_isolation")], tmp, now=lambda: NOW)
            self.assertEqual(summary["allowed"], 1)
            self.assertEqual(summary["require_approval"], 1)
            self.assertEqual(summary["denied"], 0)
            self.assertTrue(summary["evidence_valid"])

    def test_pii_is_redacted_in_ledger(self):
        with tempfile.TemporaryDirectory() as tmp:
            run([event(1)], tmp, now=lambda: NOW)
            rows = [json.loads(line) for line in (Path(tmp) / "ledger.jsonl").read_text().splitlines()]
            self.assertEqual(len(rows), 1)
            self.assertNotIn("alice@example.com", rows[0]["message"])
            self.assertIn("[REDACTED:email]", rows[0]["message"])

    def test_noisy_source_is_quarantined(self):
        with tempfile.TemporaryDirectory() as tmp:
            summary = run(
                [event(i) for i in range(4)],
                tmp,
                now=lambda: NOW,
                rate_per_sec=1,
                queue_size=5,
            )
            self.assertEqual(summary["quarantined"], 3)
            self.assertEqual(summary["allowed"], 1)

    def test_high_risk_routes_to_approval_not_denial(self):
        with tempfile.TemporaryDirectory() as tmp:
            high_risk = dict(event(1), risk_score=9)
            summary = run([high_risk], tmp, now=lambda: NOW)
            self.assertEqual(summary["allowed"], 0)
            self.assertEqual(summary["require_approval"], 1)
            self.assertEqual(summary["denied"], 0)
            rows = [
                json.loads(line)
                for line in (Path(tmp) / "approvals.jsonl").read_text().splitlines()
            ]
            self.assertEqual(rows[0]["decision"], "require_approval")

    def test_source_and_target_are_redacted_in_artifacts(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            risky = dict(
                event(1),
                source="host-alice@example.com",
                target="sess-123456789",
            )
            run([risky], out, now=lambda: NOW)
            combined = "\n".join(p.read_text() for p in out.iterdir() if p.is_file())
            self.assertNotIn("alice@example.com", combined)
            self.assertNotIn("123456789", combined)
            self.assertIn("[REDACTED:rin]", combined)

    def test_every_evidence_bundle_verifies(self):
        with tempfile.TemporaryDirectory() as tmp:
            run([event(1), event(2, "host_isolation")], tmp, now=lambda: NOW)
            bundles = json.loads((Path(tmp) / "evidence.json").read_text())
            self.assertTrue(bundles)
            self.assertTrue(all(verify_bundle(bundle) for bundle in bundles))


if __name__ == "__main__":
    unittest.main()
