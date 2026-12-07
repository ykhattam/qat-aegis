"""Contract tests for the Zervan-Gate client boundary.

Uses real Ed25519 signatures. No policy logic is duplicated here; the point is
to prove Qat-Aegis denies everything the gate did not authorize.
"""

from __future__ import annotations

import base64
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey  # noqa: E402

from ed25519_verifier import make_verifier  # noqa: E402
from gate_client import (  # noqa: E402
    EXTENSION_FIELDS,
    REQUIRE_APPROVAL,
    TOKEN_FIELDS,
    GateClient,
    canonical_payload,
)
from replay import ReplayCache  # noqa: E402

NOW = 1_800_000_000.0
PRIVATE = Ed25519PrivateKey.generate()
PUBLIC = PRIVATE.public_key().public_bytes_raw()
VERIFIER = make_verifier(PUBLIC)


def signed(**overrides):
    token = {
        "issuer": "bermuth-zervan-gate",
        "action": "revoke_session",
        "target": "sess-7f3a",
        "count": 1,
        "criticality_cloud": "high",
        "criticality_identity": "high",
        "ttl_expires_at": NOW + 30,
        "request_id": "req-001",
    }
    token.update(overrides)
    signature = PRIVATE.sign(canonical_payload(token))
    token["signature"] = base64.b64encode(signature).decode()
    return token


def signed_ext(**extensions):
    token = {
        "issuer": "bermuth-zervan-gate",
        "action": "revoke_session",
        "target": "sess-7f3a",
        "count": 1,
        "criticality_cloud": "high",
        "criticality_identity": "high",
        "ttl_expires_at": NOW + 30,
        "request_id": "req-002",
        **extensions,
    }
    fields = TOKEN_FIELDS + tuple(f for f in EXTENSION_FIELDS if f in token)
    signature = PRIVATE.sign(canonical_payload(token, fields))
    token["signature"] = base64.b64encode(signature).decode()
    return token


class GateClientTests(unittest.TestCase):
    def setUp(self):
        self.client = GateClient(VERIFIER, now=lambda: NOW)

    def test_accepts_valid_tier1_token(self):
        self.assertTrue(self.client.accept(signed()))

    def test_denies_wildcard_target(self):
        self.assertFalse(self.client.accept(signed(target="*")))

    def test_denies_missing_dual_tag(self):
        token = signed()
        del token["criticality_identity"]
        self.assertFalse(self.client.accept(token))

    def test_denies_criticality_mismatch(self):
        self.assertFalse(self.client.accept(signed(criticality_identity="low")))

    def test_denies_expired_ttl(self):
        self.assertFalse(self.client.accept(signed(ttl_expires_at=NOW - 1)))

    def test_denies_count_out_of_bounds(self):
        self.assertFalse(self.client.accept(signed(count=2)))
        self.assertFalse(self.client.accept(signed(count=0)))

    def test_denies_bad_signature(self):
        token = signed()
        token["signature"] = base64.b64encode(PRIVATE.sign(b"other payload")).decode()
        self.assertFalse(self.client.accept(token))

    def test_denies_unsigned_token(self):
        token = signed()
        del token["signature"]
        self.assertFalse(self.client.accept(token))

    def test_denies_wrong_issuer(self):
        self.assertFalse(self.client.accept(signed(issuer="someone-else")))

    def test_denies_unsigned_extra_field(self):
        self.assertFalse(self.client.accept(signed(extra_field="unsigned")))

    def test_denies_nan_expiry(self):
        self.assertFalse(self.client.accept(signed(ttl_expires_at=float("nan"))))

    def test_denies_infinite_expiry(self):
        self.assertFalse(self.client.accept(signed(ttl_expires_at=float("inf"))))

    def test_denies_malformed_signature(self):
        token = signed()
        token["signature"] = "not base64!!"
        self.assertFalse(self.client.accept(token))

    def test_denies_tier2_without_human_approval(self):
        self.assertFalse(self.client.accept(signed(action="host_isolation")))

    def test_allows_tier2_with_human_approval(self):
        token = signed(action="container_kill")
        self.assertTrue(self.client.accept(token, human_approved=True))

    def test_denies_non_mapping(self):
        self.assertFalse(self.client.accept(["not", "a", "token"]))

    def test_denies_when_verifier_raises(self):
        client = GateClient(lambda _payload, _sig: (_ for _ in ()).throw(RuntimeError("down")), now=lambda: NOW)
        self.assertFalse(client.accept(signed()))

    def test_replayed_request_id_is_denied(self):
        client = GateClient(VERIFIER, now=lambda: NOW, replay_cache=ReplayCache(now=lambda: NOW))
        self.assertTrue(client.accept(signed()))
        self.assertFalse(client.accept(signed()))

    def test_tier2_denial_returns_require_approval_verdict(self):
        decision = self.client.accept(signed(action="host_isolation"))
        self.assertEqual(decision.verdict, "require_approval")
        self.assertEqual(decision, REQUIRE_APPROVAL)

    def test_allow_verdict_is_allow(self):
        self.assertEqual(self.client.accept(signed()).verdict, "allow")

    def test_accepts_extension_token(self):
        token = signed_ext(
            blast_radius="one session",
            rollback="recreate session",
            risk_score=3,
            nonce="n-1",
            idempotency_key="i-1",
        )
        self.assertEqual(self.client.accept(token).verdict, "allow")

    def test_extension_token_rejected_when_disabled(self):
        client = GateClient(VERIFIER, now=lambda: NOW, accept_extensions=False)
        self.assertFalse(client.accept(signed_ext(risk_score=3)))

    def test_invalid_risk_score_is_denied(self):
        for value in (11, -1, "8", True, 3.5):
            self.assertFalse(self.client.accept(signed_ext(risk_score=value)))

    def test_high_risk_returns_require_approval(self):
        decision = self.client.accept(signed_ext(risk_score=9))
        self.assertEqual(decision.verdict, "require_approval")

    def test_oversized_blast_radius_is_denied(self):
        self.assertFalse(self.client.accept(signed_ext(blast_radius="x" * 257)))

    def test_nonce_is_used_as_replay_key(self):
        client = GateClient(VERIFIER, now=lambda: NOW, replay_cache=ReplayCache(now=lambda: NOW))
        self.assertTrue(client.accept(signed_ext(nonce="same-nonce", request_id="a")))
        self.assertFalse(client.accept(signed_ext(nonce="same-nonce", request_id="b")))

    def test_canonical_payload_is_stable(self):
        a = signed()
        b = dict(reversed(list(a.items())))
        self.assertEqual(canonical_payload(a), canonical_payload(b))


if __name__ == "__main__":
    unittest.main()
