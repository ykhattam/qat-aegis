"""Level 1 adapter: Qat Lab EgyptianInvoiceSchema -> Qat-Aegis runtime events.

This module deliberately has no dependency on Qat Lab's Pydantic model: it reads
the same field names from plain mappings so Qat Lab's inference code is never
modified or imported. All actions are reversible flags only; nothing here can
pay an invoice or file a tax return.

Dual-source criticality is computed independently:
- cloud tier: derived from the invoice total amount;
- identity tier: derived from the caller-supplied issuer allowlist.

An unknown issuer yields ``unverified``, which cannot match a cloud tier, so the
gate denies fail-closed. Identifier fields (issuer_rin, receiver_id) are never
copied into the emitted event message.
"""

from __future__ import annotations

import re
from decimal import Decimal, InvalidOperation
from typing import Any, Mapping, Sequence

SOURCE = "qatlab-local"
ALLOWED_ACTIONS = ("flag_invoice", "clear_invoice_flag")
VAT_RATE = Decimal("0.14")
VAT_TOLERANCE_RATIO = Decimal("0.01")
DEFAULT_HIGH_AMOUNT = Decimal("50000")
INVOICE_NUMBER_RE = re.compile(r"^[A-Za-z0-9\-_/]+$")


def validate_action(action: str) -> str:
    """Reject anything outside the reversible flag contract."""
    if action not in ALLOWED_ACTIONS:
        raise ValueError(
            f"disallowed action {action!r}; only {ALLOWED_ACTIONS} are permitted"
        )
    return action


def _decimal(value: Any, field: str) -> Decimal:
    if isinstance(value, bool) or value is None:
        raise ValueError(f"invalid {field}")
    try:
        result = Decimal(str(value))
    except (InvalidOperation, ValueError) as exc:
        raise ValueError(f"invalid {field}") from exc
    if not result.is_finite() or result < 0:
        raise ValueError(f"invalid {field}")
    return result


def cloud_criticality(
    total_amount: Decimal,
    *,
    high_amount_threshold: Decimal = DEFAULT_HIGH_AMOUNT,
) -> str:
    return "high" if total_amount >= high_amount_threshold else "standard"


def identity_criticality(
    issuer_rin: str,
    *,
    high_issuers: Sequence[str] = (),
    standard_issuers: Sequence[str] = (),
) -> str:
    if issuer_rin in high_issuers:
        return "high"
    if issuer_rin in standard_issuers:
        return "standard"
    return "unverified"


def risk_score(
    invoice: Mapping[str, Any],
    *,
    high_amount_threshold: Decimal = DEFAULT_HIGH_AMOUNT,
) -> int:
    """Derive a 0..10 score from VAT anomaly, total mismatch and amount."""
    subtotal = _decimal(invoice.get("subtotal"), "subtotal")
    vat = _decimal(invoice.get("vat_amount"), "vat_amount")
    total = _decimal(invoice.get("total_amount"), "total_amount")
    score = 0
    tolerance = max(subtotal * VAT_TOLERANCE_RATIO, Decimal("1"))
    if abs(vat - subtotal * VAT_RATE) > tolerance:
        score += 4
    if subtotal + vat != total:
        score += 3
    if total >= high_amount_threshold:
        score += 2
    return min(score, 10)


def invoice_to_event(
    invoice: Mapping[str, Any],
    *,
    action: str = "flag_invoice",
    high_issuers: Sequence[str] = (),
    standard_issuers: Sequence[str] = (),
    high_amount_threshold: Decimal = DEFAULT_HIGH_AMOUNT,
) -> dict[str, Any]:
    """Map one Qat Lab invoice dict to a runtime event."""
    validate_action(action)
    if not isinstance(invoice, Mapping):
        raise ValueError("invoice must be a mapping")

    number = str(invoice.get("invoice_number", "")).strip()
    if not INVOICE_NUMBER_RE.match(number):
        raise ValueError("invalid invoice_number")
    issuer_rin = str(invoice.get("issuer_rin", "")).strip()
    if not issuer_rin:
        raise ValueError("missing issuer_rin")

    total = _decimal(invoice.get("total_amount"), "total_amount")
    _decimal(invoice.get("subtotal"), "subtotal")
    vat = _decimal(invoice.get("vat_amount"), "vat_amount")

    cloud = cloud_criticality(total, high_amount_threshold=high_amount_threshold)
    identity = identity_criticality(
        issuer_rin, high_issuers=high_issuers, standard_issuers=standard_issuers
    )
    score = risk_score(invoice, high_amount_threshold=high_amount_threshold)

    return {
        "source": SOURCE,
        "action": action,
        "target": f"invoice:{number}",
        "criticality_cloud": cloud,
        "criticality_identity": identity,
        "risk_score": score,
        "message": (
            f"qatlab invoice {number} total={total} EGP vat={vat} EGP "
            f"cloud={cloud} identity={identity} risk={score}"
        ),
    }
