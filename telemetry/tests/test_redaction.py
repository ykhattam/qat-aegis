"""PII redaction tests: no raw sensitive value may survive."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from redaction import luhn, redact_event, redact_text  # noqa: E402


class RedactionTests(unittest.TestCase):
    def test_email(self):
        self.assertNotIn("alice@example.com", redact_text("user alice@example.com logged in"))

    def test_ssn(self):
        self.assertNotIn("123-45-6789", redact_text("ssn 123-45-6789 seen"))

    def test_phone(self):
        self.assertNotIn("01012345678", redact_text("call 01012345678 now"))

    def test_luhn_valid_card_is_redacted(self):
        card = "4111111111111111"
        self.assertTrue(luhn(card))
        self.assertNotIn(card, redact_text(f"card {card}"))

    def test_non_luhn_number_is_kept(self):
        self.assertIn("4111111111111112", redact_text("id 4111111111111112"))

    def test_egyptian_rin_is_redacted(self):
        self.assertNotIn("123456789", redact_text("rin 123456789 on invoice"))
        self.assertIn("[REDACTED:rin]", redact_text("rin 123456789"))

    def test_egyptian_national_id_is_redacted(self):
        self.assertNotIn("12345678901234", redact_text("id 12345678901234"))
        self.assertIn("[REDACTED:national_id]", redact_text("id 12345678901234"))

    def test_nested_field_names_are_redacted(self):
        event = {"user": {"email": "alice@example.com", "name": "alice"}, "token": "abc123secret"}
        cleaned = redact_event(event)
        self.assertEqual(cleaned["user"]["email"], "[REDACTED:field]")
        self.assertEqual(cleaned["token"], "[REDACTED:field]")
        self.assertEqual(cleaned["user"]["name"], "alice")

    def test_list_values_are_redacted(self):
        cleaned = redact_event({"messages": ["mail alice@example.com"]})
        self.assertNotIn("alice@example.com", str(cleaned))


if __name__ == "__main__":
    unittest.main()
