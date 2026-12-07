# Decision record — Qat-Aegis / Zervan-Gate split (2026-12-04)

## Decision

Create Qat-Aegis as a **novel project** in `projects_dev/` and re-home its
Zervan-Gate component to **Bermuth Vector** as `platforms/bermuth-vector/gate/`.

## Rationale

- Zervan-Gate is a read-only deterministic policy gate that emits an execution
  token for a client to enforce. That is exactly Bermuth's Phase 1
  "client-side halt + cryptographically verified guardrail state" product
  thesis (`bermuth-vector/docs/MASTER_PLAN.md`), so it belongs in the
  monetization engine, not in a personal security substrate.
- Removing the gate also removes Qat-Aegis's 30-day adversarial bake from its
  critical path, so the novel project no longer competes with the GGA Q1 slot.
- Qat-Aegis keeps the pieces Bermuth should not own: physical custody, the
  out-of-band forensic archive, telemetry and deception.

## Boundary

| In Qat-Aegis | In Bermuth `gate/` |
| --- | --- |
| Human custody, FIDO2, cloud account, ACLs | OPA 1.x Rego bundles and manifests |
| WORM archive, PQC channel, key ratcheting | GBNF grammars, JSON Schemas |
| Telemetry, redaction, overflow buffers | Negative-denial unit tests |
| Canary chains and Poisson rotation | Token issuance / verification contract |
| Gate client adapter, Tier-1 execution | Signed policy bundle signing and verification |

## Interface contract (implemented; verified by interop tests)

1. Qat-Aegis sends `{action, target, criticality_cloud, criticality_identity, ttl, request_id}`.
2. Bermuth gate validates against signed read-only policy, returns
   `{decision, execution_token, expires_at}` or a structured denial.
3. Qat-Aegis accepts a token only with a valid signature, non-expired TTL,
   `target != "*"`, `count <= 1` and agreeing dual-source criticality.
4. Fail closed on any verification error. Tier-2 actions still need FIDO2.

## Governance

- GGA remains the named owner of the Jan 21 – Apr 18 2027 slot; this split is
  not a slot reassignment.
- No hardware purchase, cloud account, agent swarm or `tofu apply` is
  authorized by this decision — it only establishes ownership and structure.
- Actual spend still needs the existing Gate-0 checks.

## Open verification items (must close before Gate 0)

- [ ] OCI retention rules with 14-day lock delay vs the required WORM
      test-delete rejection; R2 bucket locks are not full S3 Object Lock.
- [x] `X25519MLKEM768` is a TLS 1.3 hybrid KEM (RFC 10024 / OpenSSL 3.5), not
      an `age` file-encryption primitive — channel design recorded in
      `docs/FEASIBILITY.md` (TLS channel + wrapped per-batch AES-256-GCM keys).
- [x] OPA v1.23.0 verified end-to-end in Bermuth: checksum-matched official
      binary, `opa fmt --fail` / `opa check` / `opa test -v` (11/11, including
      all four negative denials), signed bundle build with negative controls.
      `opa verify` is not a v1.23.0 subcommand — verification uses
      `opa build --verification-key`. GBNF parsed by llama-cli. Details in
      `bermuth-vector/gate/policy/README.md`.
- [ ] Confirm eBPF support on Ampere Ubuntu.
- [ ] Strict JSON Schema validation of real SLM pipeline output (GBNF shape
      was exercised; the 1.5B local model produced schema-shaped but
      semantically invalid values).
- [ ] Price 3 hardware FIDO2 keys and the x86 fallback; correct the `$0.00/mo`
      claim to "~$0/mo conditional, non-zero upfront/fallback exposure".
- [ ] Re-check 10–15 human-hour budget against CASMI (Dec 14, six days out on
      2026-12-08) and GGA ramp.
- [ ] Prior-art differentiation: NVIDIA Nomos (OPA + signed single-use Writ +
      blast radius + receipts) and OpenClause (default-deny OPA + HITL +
      audit) already cover the core gate pattern; AGT and AIS cover the SRE and
      canary-calibration dimensions. See `docs/INNOVATION.md` and
      `docs/PRIOR_ART.md`.
