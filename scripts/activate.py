"""Activate the Personal Lab runtime on a JSONL event stream.

Sample mode (no --input) processes two synthetic events: one Tier-1 and one
Tier-2. All actions are simulated; nothing touches a real system.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "runtime"))

from loop import run  # noqa: E402


def sample_events() -> list[dict]:
    return [
        {
            "source": "host-1",
            "action": "revoke_session",
            "target": "sess-demo-1",
            "criticality_cloud": "high",
            "criticality_identity": "high",
            "message": "user alice@example.com requested a session revoke",
        },
        {
            "source": "host-2",
            "action": "host_isolation",
            "target": "host-demo-2",
            "criticality_cloud": "high",
            "criticality_identity": "high",
            "message": "suspicious process on host-demo-2",
        },
        {
            "source": "host-3",
            "action": "revoke_session",
            "target": "sess-demo-3",
            "criticality_cloud": "high",
            "criticality_identity": "high",
            "message": "high risk session request",
            "risk_score": 9,
        },
    ]


def main() -> int:
    parser = argparse.ArgumentParser(description="Qat-Aegis Personal Lab activation")
    parser.add_argument("--input", help="JSONL file of events")
    parser.add_argument(
        "--out",
        default="/mnt/data/tmp/opencode/qat-aegis-run",
        help="output directory for ledger/evidence",
    )
    parser.add_argument("--rate", type=float, default=100.0)
    parser.add_argument("--queue-size", type=int, default=1000)
    args = parser.parse_args()

    if args.input:
        events = [
            json.loads(line)
            for line in Path(args.input).read_text().splitlines()
            if line.strip()
        ]
    else:
        events = sample_events()

    summary = run(
        events,
        args.out,
        rate_per_sec=args.rate,
        queue_size=args.queue_size,
    )
    print(json.dumps(summary, indent=2, sort_keys=True))
    print(f"artifacts: {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
