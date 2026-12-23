"""Activate Qat-Aegis Level 1 on synthetic Qat Lab invoices.

Reads invoice mappings with EgyptianInvoiceSchema field names, converts them to
runtime events with reversible flag actions only, runs the Personal Lab runtime
and checks that no raw RIN or receiver identifier leaked into artifacts.

Nothing touches Qat Lab's inference code, a client invoice, a database or a
network service.
"""

from __future__ import annotations

import argparse
import json
import sys
from decimal import Decimal
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "adapters"))
sys.path.insert(0, str(ROOT / "runtime"))

from loop import run  # noqa: E402
from qat_lab import ALLOWED_ACTIONS, SOURCE, invoice_to_event  # noqa: E402

# Synthetic demo allowlists only. Never put real RINs in this repository.
SAMPLE_HIGH_ISSUERS = ("000000002",)
SAMPLE_STANDARD_ISSUERS = ("000000001",)


def load_invoices(path: Path | None) -> list[dict[str, Any]]:
    source = path or ROOT / "adapters/samples/synthetic_invoices.jsonl"
    text = source.read_text().strip()
    if text.startswith("["):
        rows = json.loads(text)
    else:
        rows = [json.loads(line) for line in text.splitlines() if line.strip()]
    if not isinstance(rows, list) or not all(isinstance(row, dict) for row in rows):
        raise ValueError("invoice input must be a JSON list or JSONL of objects")
    return rows


def find_leaks(invoices: list[dict[str, Any]], out_dir: Path) -> list[str]:
    """Check output artifacts for raw issuer RIN or receiver identifier values."""
    sensitive = {
        str(invoice[key]).strip()
        for invoice in invoices
        for key in ("issuer_rin", "receiver_id")
        if invoice.get(key)
    }
    leaks: list[str] = []
    for path in sorted(out_dir.iterdir()):
        if not path.is_file():
            continue
        content = path.read_text()
        for value in sensitive:
            if value in content:
                leaks.append(f"{path.name}: {value}")
    return leaks


def main() -> int:
    parser = argparse.ArgumentParser(description="Qat Lab Level 1 activation")
    parser.add_argument("--input", help="JSON list or JSONL of synthetic invoices")
    parser.add_argument(
        "--out",
        default="/mnt/data/tmp/opencode/qat-lab-run",
        help="output directory for ledger, approvals, denials and evidence",
    )
    parser.add_argument("--action", default="flag_invoice", choices=ALLOWED_ACTIONS)
    parser.add_argument("--events-out", help="optional path to write JSONL events")
    parser.add_argument(
        "--high-issuers",
        default=",".join(SAMPLE_HIGH_ISSUERS),
        help="comma-separated synthetic RINs mapped to high identity criticality",
    )
    parser.add_argument(
        "--standard-issuers",
        default=",".join(SAMPLE_STANDARD_ISSUERS),
        help="comma-separated synthetic RINs mapped to standard identity criticality",
    )
    parser.add_argument("--high-amount", default="50000", help="EGP high-amount cutoff")
    args = parser.parse_args()

    invoices = load_invoices(Path(args.input) if args.input else None)
    high_issuers = tuple(item.strip() for item in args.high_issuers.split(",") if item.strip())
    standard_issuers = tuple(
        item.strip() for item in args.standard_issuers.split(",") if item.strip()
    )
    threshold = Decimal(args.high_amount)

    events = [
        invoice_to_event(
            invoice,
            action=args.action,
            high_issuers=high_issuers,
            standard_issuers=standard_issuers,
            high_amount_threshold=threshold,
        )
        for invoice in invoices
    ]
    if args.events_out:
        events_path = Path(args.events_out)
        events_path.parent.mkdir(parents=True, exist_ok=True)
        events_path.write_text(
            "".join(json.dumps(event, sort_keys=True) + "\n" for event in events)
        )

    summary = run(events, args.out)
    leaks = find_leaks(invoices, Path(args.out))
    summary.update({"source": SOURCE, "pii_leaks": leaks})
    print(json.dumps(summary, indent=2, sort_keys=True))
    print(f"artifacts: {args.out}")
    return 0 if not leaks else 1


if __name__ == "__main__":
    raise SystemExit(main())
