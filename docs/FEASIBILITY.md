# Feasibility memo — Qat-Aegis Gate 0 (2026-12-04)

Purpose: close or downgrade the open items in `DECOMPOSITION.md` before any
hardware purchase, cloud account or agent swarm is authorized.

## Verified

- **Hybrid PQC primitive.** `X25519MLKEM768` is a TLS 1.3 hybrid key-exchange
  group standardized in RFC 10024 (Aug 2026) and default in OpenSSL 3.5. It is
  a *channel* primitive, not an `age` file-encryption mode. Decision: use it for
  the gatekeeper ↔ archive TLS channel and wrap per-batch AES-256-GCM bulk keys
  negotiated there; do not claim `age` itself is post-quantum.
- **Self-hosted Canarytokens.** `thinkst/canarytokens-docker` exists under a
  BSD-3 licence with an active self-hosting community. Feasible.
- **OpenBao 2.7.3** released 2026-11-19; version in the spec is real.
- **OCI A1 shape.** 2 OCPU / 12 GB fits the Always Free envelope; a June 2026
  support note reportedly reduced A1 allowances to 3,000 OCPU-hr / 18,000 GB-hr
  per month (the spec's 1,500 / 9,000 is conservative). PAYG is reported to end
  idle reclamation; capacity can still be unavailable.

## Gaps that block the original Gate 0 wording

- **WORM is not S3 Object Lock here.** OCI Object Storage has bucket-level
  retention rules with a mandatory 14-day delay before a rule can be locked;
  R2 has bucket locks but not the full S3 Object Lock API (a community report
  shows an overwrite returning HTTP 200 under a bucket lock). Therefore the
  only acceptable evidence is the spec's own test: **delete/overwrite is
  rejected after the lock takes effect**. Until that is demonstrated, the
  `Soter-PQC` invariant is UNVERIFIED, not PASS.
- **OPA v1.23.0** is now verified in Bermuth: checksum-matched official binary,
  `opa fmt --fail`, `opa check`, `opa test -v` (11/11), signed bundle build and
  two negative controls. `opa verify` is not a v1.23.0 subcommand; signature
  verification uses `opa build --verification-key`. GBNF parsed under llama-cli.
  Strict JSON Schema validation of real SLM output is still UNVERIFIED.
- **eBPF on Ampere Ubuntu** (Tetragon/Falco) is plausible but not proven here;
  requires a smoke test on the target shape.
- **Budget.** Three FIDO2 keys are upfront spend and the x86 fallback is
  $6–8/mo. `$0.00/mo` must be read as conditional.

## Calendar

Updated 2026-12-08. CASMI closes 2026-12-14; NFL 2027-01-06; Name That LLM
2027-01-14; GGA owns the 2027-01-21 → 04-18 slot with a 2027-03-01 final.
A 30-day adversarial bake cannot complete inside the near-term windows.

## Decision

Local tranches A–C are complete. Defer custody, cloud provisioning, hardware
and the 5-agent swarm until after CASMI and an explicit scheduling decision.

- **A:** fail-closed gate client (18 tests) + Ed25519 adapter.
- **B:** identity secret scanner and OIDC lifetime policy (14 tests) + audit
  CI gate with S≥5 blocking (6 tests). Self-scan PASS.
- **C:** telemetry redaction and per-source quarantine (12 tests) + redteam
  flood simulation (3 tests, 0% global drop). Vector template parses only.
- Bermuth's gate issuer and OPA v1.23.0 bundle are verified in that repository
  (11/11 Rego tests, 8 interop tests).
