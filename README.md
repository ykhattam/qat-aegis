# Qat-Aegis (v4.2 — decomposed)

Release status: **v1.0-PERSONAL** (`RELEASE.md`). Acceptance: `bash scripts/final_check.sh`.
License: MIT. Project page: `https://ykhattam.github.io/qat-aegis/` (documentation only; no deployment claim).

**New project — pre-Gate-0. Created 2026-12-04.** Canonical path:
`research/qat-aegis/` (compat link at `projects_dev/qat-aegis`).

Qat-Aegis is a **local prototype / reference architecture** for custodian-gated
action control. Its v4.2 design targets human-held physical root of trust, an
out-of-band tamper-evident archive, attested telemetry and randomized deception,
but **none of those are deployed** — see `docs/PERSONAL_MODE.md` (Gate 0 FAIL).
It is a separate project from Qat Lab, not a guardrail product, and does **not**
own a policy gate.

## Planned ownership boundary (spec v4.2 — not deployed)

| Component | Owner |
| --- | --- |
| Physical custody, OCI PAYG gatekeeper, Tailscale ACLs | Qat-Aegis |
| `Soter-PQC` WORM / PQC forensic archive | Qat-Aegis |
| Vector / OpenTelemetry / Tetragon, edge PII redaction | Qat-Aegis |
| Canarytokens chains, fake keys, Poisson rotation | Qat-Aegis |
| OpenBao / OIDC / SPIFFE for the Qat-Aegis estate | Qat-Aegis |
| **Zervan-Gate (OPA / GBNF / JSON Schema / negative tests)** | **Bermuth Vector** — `platforms/bermuth-vector/gate/` |
| Tier-1 execution on gate token, Tier-2 FIDO2 sign-off | Qat-Aegis |

## Interface to Bermuth's gate

Qat-Aegis sends a signed action request (action, non-wildcard target, dual-source
asset criticality, TTL) and receives a signed execution token or a denial. It
never executes raw model output, never writes policy, and fails closed on an
unsigned or unverifiable token. The spec requires FIDO2-authenticated human
approval for Tier-2 destructive actions; Personal Lab Mode has no hardware keys
and uses an owned platform authenticator or TOTP for simulated approvals.

## Status and constraints

- No cloud account, hardware, worktrees or agents have been created.
- **Tranche A (local code only) done:** fail-closed gate-client contract with
  real Ed25519 verification and 15 passing tests. See `docs/FEASIBILITY.md`.
- **Tranche B (local code only) done:** identity secret scanner + OIDC lifetime
  policy (14 tests) and audit CI gate with S>=5 blocking (6 tests). Self-scan
  of this repo returns PASS.
- **Tranche C (local code only) done:** telemetry PII redaction and per-source
  quarantine (12 tests) plus a redteam flood simulator (3 tests, 0% drop).
  `vector.toml.example` parses but is not Vector-runtime-tested.
- **Tranche D (prior-art adoptions) done:** single-use replay cache,
  three-valued verdicts, and independently verifiable signed evidence bundles.
- **Coordinated rollout ready:** the client accepts Bermuth's opt-in extension
  fields; the issuer flag remains off until you canary it.
- **Activation layer:** `scripts/activate.py` runs events through redaction,
  quarantine, gate, simulated action ledger and signed evidence.
- **Post-release research:** synthetic conformal calibration study (`redteam/calibration.py`,
  6 tests); see `docs/CALIBRATION_METHOD.md`. Results are not deployment evidence.
- **Self-attack probe:** 16 synthetic adversarial cases, 16/16 defenses held.
- **Qat Lab redaction gap closed:** 9-digit RIN and 14-digit national ID are now
  stripped from telemetry.
- **Level 1 Qat Lab adapter implemented (2026-12-24):** reversible flag actions,
  dual-source criticality, VAT/amount risk routing, signed evidence and PII leak
  check on synthetic invoices. See `adapters/README.md`.
- **96 local tests passing.** Innovation status: reference architecture, not
  yet a defensible novel method — see `docs/INNOVATION.md`. Conformance map:
  `tests/CONFORMANCE.md`.
- Does **not** claim the Q1 2027 slot — GGA remains its owner per
  `Q1_2027_TARGET_DECISION.md`.
- Not a revenue engine. Potential future value is local Qat Lab hardening and
  feeding Bermuth's Phase 1 attestation story; no production integration exists
  and nothing here is part of Qat Lab's zero-persistence pipeline.
- `$0.00/mo` is conditional, not absolute: hardware FIDO2 keys are upfront
  spend and the x86 fallback node costs $6–8/mo if invoked.

## Documents

- `SPEC.md` — decomposed v4.2 specification.
- `docs/DECOMPOSITION.md` — decision record and open verification items.
- `docs/FEASIBILITY.md` — Gate 0 verification results and local tranche status.
- `docs/INNOVATION.md` — prior art, novelty dimensions and honest gaps.
- `docs/PRIOR_ART.md` — mechanism-level innovations extracted from Nomos, AGT,
  OpenClause and the AIS calibration paper.
- `docs/GATE0_RUNBOOK.md` — human-only custody/deployment checklist.
- `docs/PERSONAL_MODE.md` — zero-hardware personal use with explicit deviations.
- `docs/DEMAND_TEST.md` — guardrailed demand discovery, allowed/disallowed claims.
- `docs/DEBATE_PREP.md` — honest answers and questions for TK's review.
- `docs/APPLICATION_ROADMAP.md` — levels from local Qat Lab use to deployment.
- `adapters/README.md` — Level 1 Qat Lab adapter contract and CLI.
- `scripts/rehearsal.py` — local end-to-end dry run (9/9 checks, dev keys).
- `infra/`, `identity/`, `telemetry/`, `redteam/`, `audit/`, `gate-client/` —
  worktree homes for the five remaining agents plus the gate client adapter.
