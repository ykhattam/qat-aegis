# Application roadmap — from Personal Lab to real use (2026-12-14)

## Level 0 — complete

`v1.0-PERSONAL`: 87 local tests, self-attack 16/16, synthetic calibration study,
signed evidence bundles, activation runtime, zero spend.

## Level 1 — apply locally to Qat Lab (zero cost, **implemented 2026-12-24**)

Goal: real Qat Lab invoice decisions pass through the gate and produce signed
evidence — without changing Qat Lab's inference code.

Delivered: `adapters/qat_lab.py`, `scripts/qat_lab_activate.py`, synthetic
fixtures, 8 adapter tests and an approval-routing fix in `runtime/loop.py`
(`ApprovalRequired` now yields `require_approval` instead of `deny`). Verified
on synthetic invoices: 2 allow, 1 require_approval, 1 deny, 4 valid signed
bundles, zero PII leaks. No client invoice data was used.

- Build an adapter from `EgyptianInvoiceSchema` (`qat_lab_pipeline/schema.py`)
  to the runtime event shape:
  - `source = "qatlab-local"`
  - `action = "flag_invoice"` or `"clear_invoice_flag"` — reversible only;
    never "pay invoice" or "file return".
  - `target = invoice_number`.
  - Dual-source criticality: amount-derived cloud tag plus issuer allowlist
    identity metadata must agree.
  - `risk_score` derived from amount / VAT anomaly; a high score routes to the
    approval queue, not automatic action.
  - `message` carries only redacted fields. Egyptian RIN (9 digits) and
    national ID (14 digits) were added to `telemetry/redaction.py` on 2026-12-14.
- Feed events into `scripts/activate.py`; write ledger, approvals and signed
  evidence bundles to a local output directory.
- CI: run Qat Lab's existing tests and the Qat-Aegis identity gate on the Qat
  Lab tree. Do not duplicate Qat Lab's own test suite.
- Acceptance: a synthetic invoice produces either a ledger entry or an approval
  request plus a valid evidence bundle; no raw RIN, national ID, email or phone
  appears in artifacts.
- Boundary: no client invoice data without consent; no real filing/payment
  actions; no cloud account.

## Level 2 — deploy as a real control (requires authorization and spend)

- Gate 0 custody: 2-of-3 FIDO2 keys, isolated cloud account, zero IAM trust.
- Gatekeeper VM with PAYG, quotas, $1 alert, Tailscale-only management.
- WORM test-delete rejection, hybrid PQC channel with MTU report.
- SPIFFE workload identity, OpenBao, production signing key in HSM/KMS.
- Vector runtime validation, eBPF smoke test, kill-switch drill.
- Real benign corpus + held-out attack suite for calibration; 30-day shadow.
- Only then consider live Tier-1 automation; Tier-2 always human-approved.

## Level 3 — product / market

- Only after demand test signals (`docs/DEMAND_TEST.md`).
- Add `LICENSE` before sharing code.
- Claim differentiation only if a measured comparison beats a named baseline.

## Sequencing

CASMI closes 2026-12-14 and GGA owns the Q1 2027 slot. Level 1 is local, free
and safe to do now in small steps. Level 2 needs keys, cloud authorization and
a free calendar slot. Do not conflate the two.
