"""Local Personal Lab runtime: event -> redaction -> quarantine -> gate -> action.

Simulated actions only. Nothing here touches a cloud API, egress rule, host or
real secret. It is the "activation" layer for Personal Lab Mode.
"""

from __future__ import annotations

import json
import sys
import time
from collections.abc import Iterable, Mapping
from pathlib import Path
from typing import Any, Callable

ROOT = Path(__file__).resolve().parents[1]
DEV_ROOT = ROOT.parents[1]
sys.path.insert(0, str(ROOT / "gate-client"))
sys.path.insert(0, str(ROOT / "telemetry"))
sys.path.insert(0, str(ROOT / "audit"))
sys.path.insert(0, str(DEV_ROOT / "platforms/bermuth-vector/gate/issuer"))

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey  # noqa: E402

from ed25519_verifier import make_verifier  # noqa: E402
from evidence import sign_bundle, verify_bundle  # noqa: E402
from gate_client import GateClient  # noqa: E402
from issuer import ApprovalRequired, GateIssuer, PolicyViolation, RateLimiter  # noqa: E402
from overflow import QuarantineBuffer  # noqa: E402
from redaction import redact_event, redact_text  # noqa: E402
from replay import ReplayCache  # noqa: E402


def run(
    events: Iterable[Mapping[str, Any]],
    out_dir: Path | str,
    *,
    now: Callable[[], float] | None = None,
    rate_per_sec: float = 100.0,
    queue_size: int = 1000,
) -> dict[str, Any]:
    """Process events and write ledger, approvals, denials, evidence and summary."""
    clock = now or time.time
    output = Path(out_dir)
    output.mkdir(parents=True, exist_ok=True)

    issuer = GateIssuer(emit_extensions=True, rate_limiter=RateLimiter(limit=100))
    client = GateClient(
        make_verifier(issuer.public_key_bytes()),
        now=clock,
        replay_cache=ReplayCache(now=clock),
    )
    buffer = QuarantineBuffer(
        rate_per_sec=rate_per_sec, queue_size=queue_size, now=clock
    )
    evidence_key = Ed25519PrivateKey.generate()

    ledger: list[dict[str, Any]] = []
    approvals: list[dict[str, Any]] = []
    denials: list[dict[str, Any]] = []
    bundles: list[dict[str, Any]] = []
    quarantined: list[dict[str, Any]] = []

    for index, event in enumerate(events):
        current = clock()
        source = redact_text(str(event.get("source", "unknown")))
        cleaned = redact_event(event)
        if not buffer.ingest(source, cleaned).accepted:
            quarantined.append({"index": index, "source": source})
            continue

        action = cleaned.get("action")
        target = cleaned.get("target")
        if not isinstance(action, str) or not isinstance(target, str):
            decision_doc = {
                "index": index,
                "source": source,
                "decision": "deny",
                "reason": "missing action or target",
            }
            denials.append(decision_doc)
            bundles.append(sign_bundle(decision_doc, evidence_key, now=current))
            continue

        score = event.get("risk_score", 3)
        if isinstance(score, bool) or not isinstance(score, int) or not 0 <= score <= 10:
            score = 3
        request = {
            "action": action,
            "target": target,
            "count": 1,
            "criticality_cloud": cleaned.get("criticality_cloud", "high"),
            "criticality_identity": cleaned.get("criticality_identity", "high"),
            "ttl_expires_at": current + 30,
            "request_id": f"req-{index}",
            "blast_radius": f"one {target}",
            "rollback": f"restore {target}",
            "risk_score": score,
            "nonce": f"nonce-{index}",
            "idempotency_key": f"idem-{index}",
        }
        try:
            token = issuer.issue_token(request, now=current)
        except ApprovalRequired as exc:
            decision_doc = {
                "index": index,
                "source": source,
                "action": action,
                "target": target,
                "message": cleaned.get("message", ""),
                "decision": "require_approval",
                "reason": exc.reason,
            }
            approvals.append(decision_doc)
            bundles.append(sign_bundle(decision_doc, evidence_key, now=current))
            continue
        except PolicyViolation as exc:
            decision_doc = {
                "index": index,
                "source": source,
                "action": action,
                "target": target,
                "decision": "deny",
                "reason": exc.reason,
            }
            denials.append(decision_doc)
            bundles.append(sign_bundle(decision_doc, evidence_key, now=current))
            continue

        decision = client.accept(token)
        decision_doc = {
            "index": index,
            "source": source,
            "action": action,
            "target": target,
            "message": cleaned.get("message", ""),
            "decision": decision.verdict,
            "reason": decision.reason,
        }
        bundles.append(sign_bundle(decision_doc, evidence_key, now=current))
        if decision.verdict == "allow":
            ledger.append(decision_doc)
        elif decision.verdict == "require_approval":
            approvals.append(decision_doc)
        else:
            denials.append(decision_doc)

    def write_jsonl(name: str, rows: list[dict[str, Any]]) -> None:
        (output / name).write_text(
            "".join(json.dumps(row, sort_keys=True) + "\n" for row in rows)
        )

    write_jsonl("ledger.jsonl", ledger)
    write_jsonl("approvals.jsonl", approvals)
    write_jsonl("denials.jsonl", denials)
    write_jsonl("quarantine.jsonl", quarantined)
    (output / "evidence.json").write_text(
        json.dumps(bundles, indent=2, sort_keys=True) + "\n"
    )
    summary = {
        "processed": len(ledger) + len(approvals) + len(denials),
        "allowed": len(ledger),
        "require_approval": len(approvals),
        "denied": len(denials),
        "quarantined": len(quarantined),
        "evidence_bundles": len(bundles),
        "evidence_valid": all(verify_bundle(bundle) for bundle in bundles),
        "drop_rate": buffer.drop_rate(),
    }
    (output / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    return summary
