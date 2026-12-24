# Level 1 adapters — local application only

`qat_lab.py` maps Qat Lab `EgyptianInvoiceSchema`-shaped invoice dicts into
`runtime/loop.py` events. It has **no dependency on Qat Lab's inference code**
and makes no network or database calls.

## Contract

- `source = "qatlab-local"`
- `action`: `flag_invoice` or `clear_invoice_flag` only — reversible flags.
  Paying an invoice, filing a return or any Tier-2 action is rejected before
  an event is produced.
- `target = "invoice:<invoice_number>"` (non-wildcard, single target).
- Dual-source criticality:
  - `criticality_cloud` from the total amount (default high cutoff 50,000 EGP);
  - `criticality_identity` from caller-supplied issuer allowlists.
  Unknown issuer → `unverified`, so the gate denies fail-closed on mismatch.
- `risk_score` (0..10) from 14% VAT deviation (+4), total mismatch (+3) and
  high amount (+2); score ≥ 8 routes to the approval queue.
- `issuer_rin` and `receiver_id` are never copied into the event message;
  artifacts are additionally checked for raw identifier leaks.

## Run

```sh
python3 scripts/qat_lab_activate.py --out /mnt/data/tmp/opencode/qat-lab-run
```

Optional: `--input <json-or-jsonl>`, `--action clear_invoice_flag`,
`--events-out <path>` (feed into `scripts/activate.py --input`),
`--high-issuers`, `--standard-issuers`, `--high-amount`.

The bundled `samples/synthetic_invoices.jsonl` uses synthetic identifiers only
(`00000000x`, `00000000000x`) and exercises all three non-quarantine outcomes:
2 allow, 1 require_approval, 1 deny (dual-source mismatch), with 4 valid signed
evidence bundles and zero PII leaks.

## Boundaries

**Zero-persistence conflict:** Qat Lab's headline guarantee is "Invoice Data
Zero Persistence — no logs, cloud storage, or telemetry". This adapter writes
a ledger and signed evidence bundles containing invoice numbers, amounts and
risk scores. Even though RIN and receiver ID are stripped, that is persistence.
Never enable it on real client invoices as part of Qat Lab's default pipeline;
it requires explicit, separate opt-in and consent, and must be presented as a
separate experiment, not a Qat Lab feature.

Also: no real filing/payment actions; no cloud account; no changes to Qat Lab.
Allowlist values in this repo are synthetic fixtures, never real RINs.
