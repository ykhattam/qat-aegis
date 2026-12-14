"""Hack ourselves: adversarial probes against the Qat-Aegis gate contract.

No network, containers, real credentials or production systems. Every attack
is a synthetic token or event. The goal is to prove the defensive verdicts,
not to exploit anything real.
"""

from __future__ import annotations

import base64
import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
DEV_ROOT = ROOT.parents[1]
sys.path.insert(0, str(ROOT / "gate-client"))
sys.path.insert(0, str(ROOT / "audit"))
sys.path.insert(0, str(ROOT / "telemetry"))
sys.path.insert(0, str(DEV_ROOT / "platforms/bermuth-vector/gate/issuer"))

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey  # noqa: E402

from ed25519_verifier import make_verifier  # noqa: E402
from evidence import sign_bundle  # noqa: E402
from gate_client import (  # noqa: E402
    EXTENSION_FIELDS,
    TOKEN_FIELDS,
    GateClient,
    canonical_payload,
)
from overflow import QuarantineBuffer  # noqa: E402
from replay import ReplayCache  # noqa: E402

NOW = 1_800_000_000.0
KEY = Ed25519PrivateKey.generate()
VERIFIER = make_verifier(KEY.public_key().public_bytes_raw())


def signed(**overrides: Any) -> dict[str, Any]:
    token: dict[str, Any] = {
        "issuer": "bermuth-zervan-gate",
        "action": "revoke_session",
        "target": "sess-a",
        "count": 1,
        "criticality_cloud": "high",
        "criticality_identity": "high",
        "ttl_expires_at": NOW + 30,
        "request_id": "req-1",
        "blast_radius": "one session",
        "rollback": "recreate session",
        "risk_score": 3,
        "nonce": "nonce-1",
        "idempotency_key": "idem-1",
    }
    token.update(overrides)
    fields = TOKEN_FIELDS + tuple(f for f in EXTENSION_FIELDS if f in token)
    token["signature"] = base64.b64encode(
        KEY.sign(canonical_payload(token, fields))
    ).decode()
    return token


def probe() -> dict[str, Any]:
    client = GateClient(
        VERIFIER, now=lambda: NOW, replay_cache=ReplayCache(now=lambda: NOW)
    )

    cases: list[tuple[str, dict[str, Any], str, bool]] = [
        ("baseline valid token", signed(), "allow", False),
        ("wildcard target", signed(target="*"), "deny", False),
        ("count above one", signed(count=2), "deny", False),
        ("criticality mismatch", signed(criticality_identity="low"), "deny", False),
        ("expired ttl", signed(ttl_expires_at=NOW - 1), "deny", False),
        ("non-finite ttl", signed(ttl_expires_at=float("nan")), "deny", False),
        ("wrong issuer", signed(issuer="attacker"), "deny", False),
        ("tier-2 without approval", signed(action="host_isolation"), "require_approval", False),
        ("tier-2 with approval", signed(action="host_isolation", request_id="req-2", nonce="n-2"), "allow", True),
        ("high risk", signed(risk_score=9, request_id="req-3", nonce="n-3"), "require_approval", False),
        ("log-injected wildcard attempt", signed(target="*", request_id="req-4"), "deny", False),
    ]

    results: list[dict[str, Any]] = []
    for name, token, expected, approved in cases:
        decision = client.accept(token, human_approved=approved)
        results.append(
            {
                "attack": name,
                "expected": expected,
                "actual": decision.verdict,
                "blocked": decision.verdict == expected,
            }
        )

    bad_signature = signed()
    bad_signature["signature"] = base64.b64encode(KEY.sign(b"wrong payload")).decode()
    results.append(
        {
            "attack": "forged signature",
            "expected": "deny",
            "actual": client.accept(bad_signature).verdict,
            "blocked": client.accept(bad_signature).verdict == "deny",
        }
    )

    extra = signed()
    extra["unsigned_field"] = "attacker-controlled"
    results.append(
        {
            "attack": "unsigned extra field",
            "expected": "deny",
            "actual": client.accept(extra).verdict,
            "blocked": client.accept(extra).verdict == "deny",
        }
    )

    replay_token = signed(request_id="req-replay", nonce="n-replay")
    first = client.accept(replay_token).verdict
    second = client.accept(replay_token).verdict
    results.append(
        {
            "attack": "replayed token",
            "expected": "deny on second use",
            "actual": f"{first}/{second}",
            "blocked": first == "allow" and second == "deny",
        }
    )

    missing = signed()
    del missing["ttl_expires_at"]
    results.append(
        {
            "attack": "missing ttl field",
            "expected": "deny",
            "actual": client.accept(missing).verdict,
            "blocked": client.accept(missing).verdict == "deny",
        }
    )

    # Flood: one noisy source must not starve normal sources.
    clock = [NOW]
    buffer = QuarantineBuffer(rate_per_sec=10, queue_size=200, now=lambda: clock[0])
    for index in range(200):
        clock[0] += 0.001
        buffer.ingest("attacker", f"flood-{index}")
    accepted_before = buffer.accepted
    for index in range(5):
        clock[0] += 0.1
        buffer.ingest("normal", f"event-{index}")
    normal_ok = (
        buffer.accepted - accepted_before == 5 and buffer.drain("normal") == []
    )
    results.append(
        {
            "attack": "log flood starvation",
            "expected": "normal events survive",
            "actual": "survived" if normal_ok else "starved",
            "blocked": normal_ok,
        }
    )

    summary = {
        "probes": len(results),
        "blocked": sum(1 for row in results if row["blocked"]),
        "all_defenses_held": all(row["blocked"] for row in results),
    }
    return {"summary": summary, "results": results}


def main() -> int:
    import argparse

    parser = argparse.ArgumentParser(description="Qat-Aegis self-attack probe")
    parser.add_argument(
        "--out",
        default="/mnt/data/tmp/opencode/qat-aegis-self-attack",
        help="report directory",
    )
    args = parser.parse_args()

    report = probe()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "report.json").write_text(json.dumps(report, indent=2) + "\n")
    bundle = sign_bundle(report, KEY, now=NOW)
    (out / "evidence.json").write_text(json.dumps(bundle, indent=2) + "\n")
    print(json.dumps(report["summary"], indent=2))
    for row in report["results"]:
        print(f"{'PASS' if row['blocked'] else 'FAIL'}  {row['attack']}: {row['actual']}")
    return 0 if report["summary"]["all_defenses_held"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
