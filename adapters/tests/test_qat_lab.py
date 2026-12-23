"""Level 1 Qat Lab adapter tests (synthetic invoices only)."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "adapters"))
sys.path.insert(0, str(ROOT / "runtime"))
sys.path.insert(0, str(ROOT / "audit"))
sys.path.insert(0, str(ROOT / "scripts"))

from evidence import verify_bundle  # noqa: E402
from loop import run  # noqa: E402
from qat_lab import (  # noqa: E402
    ALLOWED_ACTIONS,
    SOURCE,
    cloud_criticality,
    identity_criticality,
    invoice_to_event,
    risk_score,
    validate_action,
)
from qat_lab_activate import find_leaks, load_invoices  # noqa: E402

HIGH_ISSUERS = ("000000002",)
STANDARD_ISSUERS = ("000000001",)


def sample_invoice(**overrides) -> dict:
    invoice = {
        "issuer_rin": "000000001",
        "receiver_id": "000000000001",
        "invoice_number": "INV-2026-0001",
        "date_issued": "2026-12-20",
        "currency": "EGP",
        "subtotal": "1000.00",
        "vat_amount": "140.00",
        "total_amount": "1140.00",
    }
    invoice.update(overrides)
    return invoice


class QatLabAdapterTests(unittest.TestCase):
    def test_only_reversible_actions_allowed(self):
        self.assertEqual(ALLOWED_ACTIONS, ("flag_invoice", "clear_invoice_flag"))
        for action in ("pay_invoice", "file_return", "host_isolation", "*"):
            with self.assertRaises(ValueError):
                validate_action(action)
            with self.assertRaises(ValueError):
                invoice_to_event(sample_invoice(), action=action)

    def test_clear_flag_action_is_accepted(self):
        event = invoice_to_event(
            sample_invoice(),
            action="clear_invoice_flag",
            high_issuers=HIGH_ISSUERS,
            standard_issuers=STANDARD_ISSUERS,
        )
        self.assertEqual(event["action"], "clear_invoice_flag")
        self.assertEqual(event["source"], SOURCE)

    def test_dual_source_criticality(self):
        self.assertEqual(cloud_criticality(Decimal("1140")), "standard")
        self.assertEqual(cloud_criticality(Decimal("114000")), "high")
        self.assertEqual(
            identity_criticality("000000002", high_issuers=HIGH_ISSUERS), "high"
        )
        self.assertEqual(
            identity_criticality("000000001", standard_issuers=STANDARD_ISSUERS),
            "standard",
        )
        self.assertEqual(
            identity_criticality("000000999", high_issuers=HIGH_ISSUERS),
            "unverified",
        )

    def test_risk_score_from_vat_and_amount(self):
        self.assertEqual(risk_score(sample_invoice()), 0)
        anomalous = sample_invoice(
            subtotal="100000.00", vat_amount="5000.00", total_amount="99000.00"
        )
        self.assertEqual(risk_score(anomalous), 9)

    def test_event_carries_no_rin_or_receiver_id(self):
        invoice = sample_invoice()
        event = invoice_to_event(
            invoice,
            high_issuers=HIGH_ISSUERS,
            standard_issuers=STANDARD_ISSUERS,
        )
        payload = json.dumps(event)
        self.assertNotIn(invoice["issuer_rin"], payload)
        self.assertNotIn(invoice["receiver_id"], payload)
        self.assertEqual(event["target"], "invoice:INV-2026-0001")

    def test_invalid_invoice_fields_rejected(self):
        with self.assertRaises(ValueError):
            invoice_to_event(sample_invoice(invoice_number="../etc/passwd"))
        with self.assertRaises(ValueError):
            invoice_to_event(sample_invoice(total_amount="not-a-number"))
        with self.assertRaises(ValueError):
            invoice_to_event(sample_invoice(issuer_rin=""))

    def test_synthetic_activation_end_to_end(self):
        invoices = load_invoices(ROOT / "adapters/samples/synthetic_invoices.jsonl")
        events = [
            invoice_to_event(
                invoice,
                high_issuers=HIGH_ISSUERS,
                standard_issuers=STANDARD_ISSUERS,
            )
            for invoice in invoices
        ]
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            summary = run(events, out, now=lambda: 1_800_000_000.0)
            self.assertEqual(summary["allowed"], 2)
            self.assertEqual(summary["require_approval"], 1)
            self.assertEqual(summary["denied"], 1)
            self.assertEqual(summary["evidence_bundles"], 4)
            self.assertTrue(summary["evidence_valid"])
            self.assertEqual(find_leaks(invoices, out), [])
            bundles = json.loads((out / "evidence.json").read_text())
            self.assertTrue(all(verify_bundle(bundle) for bundle in bundles))
            approvals = [
                json.loads(line)
                for line in (out / "approvals.jsonl").read_text().splitlines()
            ]
            self.assertEqual(approvals[0]["decision"], "require_approval")


if __name__ == "__main__":
    unittest.main()
