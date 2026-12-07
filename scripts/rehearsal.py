"""Local end-to-end rehearsal of the Qat-Aegis / Bermuth contract.

No cloud, hardware or production keys. Uses dev Ed25519 keys and a fixed clock
so every run is deterministic. Run from the qat-aegis repo root:

    python3 scripts/rehearsal.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEV_ROOT = ROOT.parents[1]
sys.path.insert(0, str(ROOT / "gate-client"))
sys.path.insert(0, str(ROOT / "audit"))
sys.path.insert(0, str(DEV_ROOT / "platforms/bermuth-vector/gate/issuer"))

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey  # noqa: E402

from ed25519_verifier import make_verifier  # noqa: E402
from evidence import sign_bundle, verify_bundle  # noqa: E402
from gate_client import GateClient  # noqa: E402
from issuer import GateIssuer, RateLimiter  # noqa: E402
from replay import ReplayCache  # noqa: E402

NOW = 1_800_000_000.0
results: list[tuple[str, bool]] = []


def check(label: str, condition: bool) -> None:
    results.append((label, bool(condition)))
    print(f"{'PASS' if condition else 'FAIL'}  {label}")


def new_issuer() -> GateIssuer:
    return GateIssuer(
        emit_extensions=True,
        rate_limiter=RateLimiter(limit=100),
    )


def request(action: str, target: str, risk: int = 3) -> dict:
    return {
        "action": action,
        "target": target,
        "count": 1,
        "criticality_cloud": "high",
        "criticality_identity": "high",
        "ttl_expires_at": NOW + 30,
        "request_id": f"req-{target}",
        "blast_radius": f"one {target}",
        "rollback": f"recreate {target}",
        "risk_score": risk,
        "nonce": f"nonce-{target}",
        "idempotency_key": f"idem-{target}",
    }


def main() -> int:
    issuer = new_issuer()
    client = GateClient(
        make_verifier(issuer.public_key_bytes()),
        now=lambda: NOW,
        replay_cache=ReplayCache(now=lambda: NOW),
    )

    print("1. Tier-1 execution with signed extension fields")
    token = issuer.issue_token(request("revoke_session", "sess-a"), now=NOW)
    check("extension token issued", "blast_radius" in token and "nonce" in token)
    check("client allows token", client.accept(token))

    print("2. Replay protection")
    check("same token rejected on reuse", not client.accept(token))

    print("3. Tier-2 requires human approval")
    t2_signer = new_issuer()
    t2_client = GateClient(make_verifier(t2_signer.public_key_bytes()), now=lambda: NOW)
    t2 = t2_signer.issue_token(request("host_isolation", "host-b"), now=NOW)
    check("tier-2 denied without approval", t2_client.accept(t2).verdict == "require_approval")
    t2_approved = t2_signer.issue_token(request("host_isolation", "host-c"), now=NOW)
    check(
        "tier-2 allowed with approval",
        t2_client.accept(t2_approved, human_approved=True),
    )

    print("4. High-risk score withholds a Tier-1 token")
    high = new_issuer().issue(request("revoke_session", "sess-e", risk=9), now=NOW)
    check("no token issued at risk 9", high.verdict == "require_approval" and high.token is None)

    print("5. Tampering is denied")
    tampered = dict(token)
    tampered["target"] = "*"
    check("tampered token denied", not client.accept(tampered))

    print("6. Evidence bundle")
    key = Ed25519PrivateKey.generate()
    bundle = sign_bundle({"event": "rehearsal", "verdict": "allow"}, key, now=NOW)
    check("bundle verifies", verify_bundle(bundle))
    bad = dict(bundle)
    bad["document"] = {"event": "rehearsal", "verdict": "deny"}
    check("tampered bundle rejected", not verify_bundle(bad))

    failed = [label for label, ok in results if not ok]
    print(f"\n{len(results) - len(failed)}/{len(results)} checks passed")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
