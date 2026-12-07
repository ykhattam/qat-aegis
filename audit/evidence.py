"""Ed25519-signed evidence bundles with an embedded public key.

Adapted from OpenClause's independently verifiable evidence bundles and the
AGT/Nomos signed-ledger pattern. The dev key path is explicitly not production
key management: use an HSM/KMS-held key in deployment.
"""

from __future__ import annotations

import argparse
import base64
import json
import sys
import time
from collections.abc import Mapping
from pathlib import Path
from typing import Any

from cryptography.hazmat.primitives.asymmetric.ed25519 import (
    Ed25519PrivateKey,
    Ed25519PublicKey,
)

SCHEMA_VERSION = "1.0"
BUNDLE_FIELDS = ("schema_version", "document", "signature", "public_key")


def canonical(document: Mapping[str, Any]) -> bytes:
    return json.dumps(
        document, sort_keys=True, separators=(",", ":"), ensure_ascii=False
    ).encode("utf-8")


def sign_bundle(
    document: Mapping[str, Any],
    private_key: Ed25519PrivateKey | None = None,
    *,
    now: float | None = None,
) -> dict[str, Any]:
    key = private_key or Ed25519PrivateKey.generate()
    signed_document = {
        "document": dict(document),
        "schema_version": SCHEMA_VERSION,
        "signed_at": time.time() if now is None else float(now),
    }
    signature = base64.b64encode(key.sign(canonical(signed_document))).decode("ascii")
    return {
        **signed_document,
        "signature": signature,
        "public_key": key.public_key().public_bytes_raw().hex(),
    }


def verify_bundle(
    bundle: Mapping[str, Any], public_key_bytes: bytes | None = None
) -> bool:
    if any(field not in bundle for field in BUNDLE_FIELDS):
        return False
    if bundle["schema_version"] != SCHEMA_VERSION:
        return False
    signed_document = {
        "document": bundle["document"],
        "schema_version": bundle["schema_version"],
        "signed_at": bundle.get("signed_at"),
    }
    try:
        key_bytes = (
            bytes.fromhex(bundle["public_key"])
            if public_key_bytes is None
            else public_key_bytes
        )
        signature = base64.b64decode(bundle["signature"], validate=True)
        if len(signature) != 64:
            return False
        Ed25519PublicKey.from_public_bytes(key_bytes).verify(
            signature, canonical(signed_document)
        )
    except Exception:
        return False
    return True


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Qat-Aegis evidence bundle tool")
    sub = parser.add_subparsers(dest="command", required=True)
    sign = sub.add_parser("sign")
    sign.add_argument("input")
    sign.add_argument("output")
    sign.add_argument("--key", help="path to raw 32-byte Ed25519 private key")
    verify = sub.add_parser("verify")
    verify.add_argument("bundle")
    verify.add_argument("--key", help="path to raw 32-byte Ed25519 public key")
    args = parser.parse_args(argv)

    if args.command == "sign":
        document = json.loads(Path(args.input).read_text())
        key = None
        if args.key:
            key = Ed25519PrivateKey.from_private_bytes(Path(args.key).read_bytes())
        else:
            print("warning: using ephemeral dev key; not production evidence", file=sys.stderr)
        bundle = sign_bundle(document, key)
        Path(args.output).write_text(json.dumps(bundle, indent=2) + "\n")
        return 0

    bundle = json.loads(Path(args.bundle).read_text())
    key_bytes = Path(args.key).read_bytes() if args.key else None
    ok = verify_bundle(bundle, key_bytes)
    print("EVIDENCE: VALID" if ok else "EVIDENCE: INVALID")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
