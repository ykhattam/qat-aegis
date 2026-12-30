# Qat-Aegis v1.0-PERSONAL — release note

Date: 2026-12-08. Cost incurred: **$0.00**. Hardware purchased: **none**.
Cloud accounts provisioned: **none**. Production keys: **none**.

## What is finished

- **Gate contract:** signed Ed25519 tokens, strict fail-closed validation,
  replay protection, extension fields, three-valued verdicts.
- **Bermuth integration:** issuer + verified OPA v1.23.0 policy bundle; interop
  proven in both default and extension modes.
- **Identity/CI:** secret scanner, OIDC/JIT lifetime policy, S≥5 merge blocking.
- **Telemetry:** PII redaction, per-source quarantine, flood gate (<1% drop),
  Vector template (TOML-checked).
- **Deception:** flood simulator; canary calibration still a target, not data.
- **Evidence:** Ed25519-signed bundles with embedded key and independent verifier.
- **Activation:** runtime pipeline from event → redaction → quarantine → gate →
  simulated action ledger / approvals / denials → signed evidence.
- **Docs:** SPEC v4.2, DECOMPOSITION, FEASIBILITY, INNOVATION, PRIOR_ART,
  GATE0_RUNBOOK, PERSONAL_MODE, ADRs 0001–0003, CONFORMANCE map.
- **Verification:** 77 tests, rehearsal 9/9, activation sample, CI self-scan PASS.

One-shot acceptance: `bash scripts/final_check.sh`.

## Post-release addendum (2026-12-14)

A synthetic conformal calibration study was added to `redteam/` with 6 tests;
total local tests are now 87 after adding the self-attack probe and Egyptian
ID redaction. It is a model study, not evidence, and does not
change the v1.0-PERSONAL status or any claim above.

## Level 1 addendum (2026-12-24)

Added `adapters/qat_lab.py`, `scripts/qat_lab_activate.py`, synthetic fixtures
and 8 tests, plus an `ApprovalRequired` routing fix in `runtime/loop.py`.
Total local tests: 96. Uses synthetic identifiers only; no client invoice data,
no changes to Qat Lab, no deployment. Does not change v1.0-PERSONAL status or
any Gate 0 deviation.

## Deliberately not finished

These require money, hardware, cloud or measured data and are **not** claimed:

- FIDO2 custody, secondary cloud account, gatekeeper VM, Tailscale ACLs.
- WORM test-delete rejection, PQC/MTU report, SPIFFE workload identity.
- eBPF runtime validation, Vector runtime validation, kill-switch drill.
- 30-day shadow bake, conformal canary FP/recall measurements.
- Production signing key, shared replay/rate state, Rust proxy integration.
- `EMIT_EXTENSIONS` remains off; JSON Schema and GBNF remain v1.
- Any novelty or compliance claim beyond "reference architecture".

## Status

**Personal Lab Mode — complete.** Not production, not CGSA-compliant, not a
sellable security product. Reopen Gate 0 only with keys, a cloud decision and a
free calendar slot. MIT `LICENSE` added 2026-12-24; the repository is public at
`ykhattam/qat-aegis` with documentation Pages, which is not a product launch.
