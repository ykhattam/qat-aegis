"""Ed25519 signature verifier for Zervan-Gate tokens (production adapter).

Bermuth signs the canonical payload produced by `gate_client.canonical_payload`
and base64-encodes the 64-byte Ed25519 signature.
"""

from __future__ import annotations

import base64
from typing import Callable

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey


def make_verifier(public_key_bytes: bytes) -> Callable[[bytes, str], bool]:
    public_key = Ed25519PublicKey.from_public_bytes(public_key_bytes)

    def verify(payload: bytes, signature_b64: str) -> bool:
        try:
            signature = base64.b64decode(signature_b64, validate=True)
        except (ValueError, TypeError):
            return False
        if len(signature) != 64:
            return False
        try:
            public_key.verify(signature, payload)
        except InvalidSignature:
            return False
        return True

    return verify
