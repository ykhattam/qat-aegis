"""Evidence bundle tests: verification must be independently reproducible."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

AUDIT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(AUDIT))

from cryptography.hazmat.primitives.asymmetric.ed25519 import (  # noqa: E402
    Ed25519PrivateKey,
)

from evidence import sign_bundle, verify_bundle  # noqa: E402


class EvidenceTests(unittest.TestCase):
    def setUp(self):
        self.key = Ed25519PrivateKey.generate()

    def test_roundtrip_with_embedded_key(self):
        bundle = sign_bundle({"event": "deploy", "decision": "allow"}, self.key, now=100)
        self.assertTrue(verify_bundle(bundle))

    def test_roundtrip_with_supplied_key(self):
        bundle = sign_bundle({"event": "deploy"}, self.key, now=100)
        self.assertTrue(verify_bundle(bundle, self.key.public_key().public_bytes_raw()))

    def test_tampered_document_is_rejected(self):
        bundle = sign_bundle({"event": "deploy"}, self.key, now=100)
        bundle["document"]["event"] = "delete"
        self.assertFalse(verify_bundle(bundle))

    def test_wrong_supplied_key_is_rejected(self):
        bundle = sign_bundle({"event": "deploy"}, self.key, now=100)
        other = Ed25519PrivateKey.generate().public_key().public_bytes_raw()
        self.assertFalse(verify_bundle(bundle, other))

    def test_missing_field_is_rejected(self):
        bundle = sign_bundle({"event": "deploy"}, self.key, now=100)
        del bundle["signature"]
        self.assertFalse(verify_bundle(bundle))

    def test_wrong_schema_version_is_rejected(self):
        bundle = sign_bundle({"event": "deploy"}, self.key, now=100)
        bundle["schema_version"] = "9.9"
        self.assertFalse(verify_bundle(bundle))


if __name__ == "__main__":
    unittest.main()
