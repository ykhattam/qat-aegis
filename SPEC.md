# Qat-Aegis v4.2 — decomposed production specification

Derived from the owner-supplied v4.1 "Final Frozen Production Specification"
(2026-12-04). **Single change:** Zervan-Gate (Agent 4, OPA/GBNF/JSON Schema,
policy bundles and negative tests) is re-homed to
`platforms/bermuth-vector/gate/`. Everything below describes the remaining
Qat-Aegis scope; the original v4.1 text is the source of record for wording.

## 1. Core invariants (non-negotiable)

1. **Physical Root-of-Trust Custody (CGSA).** Agents generate, test and audit
   100% of code, schemas and policies in isolated Git worktrees, but only the
   human custodian holds hardware FIDO2 passkeys, provisions the isolated cloud
   account, binds Tailscale/WireGuard ACLs and approves Tier-2 actions.
2. **Out-of-Band WORM-PQC Anchor (`Soter-PQC`).** Forensic logs ship to a
   secondary account with zero cross-account IAM trust, immutable retention,
   and hybrid `X25519MLKEM768` key exchange with symmetric bulk-key ratcheting
   to defeat harvest-now-decrypt-later.
3. **Tiered Containment SLAs.** Tier 1 (automated, <60 s): reversible circuit
   breakers — egress block, session/token revocation, buffer quarantine. Tier 2
   (human-approved, no SLA): host isolation, container/VM kill, DB/network
   severance, held behind Tier-1 throttles until FIDO2 sign-off.
4. **Bounded Operational Indeterminism (SBCF).** Multi-hop canary chains rotate
   on randomized Poisson schedules with two-sided calibration: <1% operational
   false-positive rate **and** >95% synthetic multi-hop recall.
5. **External Gate Dependency (new).** Every automated action carries a signed
   execution token issued by Bermuth's Zervan-Gate. Qat-Aegis is a gate client,
   never a policy authority; unsigned, expired or unverifiable tokens deny.

## 2. Stack (remaining scope)

| Subsystem | Tool / service | Hardening |
| --- | --- | --- |
| Gatekeeper node | OCI Ampere A1 `VM.Standard.A1.Flex`, PAYG, 2 OCPU / 12 GB | Ubuntu minimal, no public SSH, Tailscale-only management, compartment quota + $1 billing alert |
| Emergency fallback | OpenTofu + 1-click bootstrap in WORM bucket | Cold x86 VPS $6–8/mo, <5 min, $0 until triggered |
| Out-of-band archive | Secondary cloud account, OCI Object Storage / R2, `age`/OpenSSL | Zero IAM trust; retention lock verified by test-delete rejection; hybrid PQC channel |
| Identity & secrets | OpenBao 2.7.3, cloud OIDC, SPIFFE/SPIRE | 15-min OIDC TTL, 30-min max JIT, static `.env` secrets purged |
| Telemetry | Vector + OTel Collector + Tetragon/Falco | Edge PII stripping, per-source overflow buffers, SPIFFE-signed batches |
| AI triage | Local SLM via llama.cpp (`Q4_K_M`) | Read-only advisory parser, GBNF JSON grammar, 100k tokens/hr cap, overflow to deterministic rules |
| Deception | Self-hosted Canarytokens, fake IAM keys, Watchtower/Dependabot | Multi-hop chains, 90-day randomized seed rotation |

## 3. Monorepo blueprint (five agents + gate client)

```text
qat-aegis/
├── infra/        # Agent 1: OpenTofu, OCI PAYG compartment, budget alert, WORM bucket, Tailscale ACLs
├── identity/     # Agent 2: OpenBao namespaces, OIDC trust, SPIFFE/SPIRE, secret scanner
├── telemetry/    # Agent 3: Vector TOML, PII redaction, overflow buffers, eBPF rules
├── redteam/      # Agent 5: sandbox twin, multi-hop canaries, prompt-injection/flood fuzzers
├── audit/        # Agent 6: cross-model PR auditor, CI runner
└── gate-client/  # adapter to Bermuth Zervan-Gate; no policy files live here
```

Agent 4's original `/gate` directory and all `policy/*.rego`,
`policy/*_test.rego`, GBNF grammars and JSON Schemas belong to
`platforms/bermuth-vector/gate/`.

## 4. State machine (adjusted)

- **State 0 — custody and quotas.** Human creates secondary account, enrolls
  2-of-3 FIDO2 keys, enables PAYG with quota and alert, binds Tailscale. Exit:
  zero cross-account IAM links, WORM test-delete rejection, 100% OIDC-issued
  CI credentials, PQC log write with no MTU fragmentation.
- **State 1 — attested telemetry and canaries.** Deploy Vector/Tetragon with
  signed batches and PII redaction; deploy canary chains. Exit: 100% batch
  signature pass, drop rate <1% under flood, canary FP <1% and recall >95%.
- **State 2 — integration bake.** Bermuth owns the 30-day Zervan-Gate
  adversarial bake; Qat-Aegis consumes the signed bundle at its boundary and
  verifies token propagation. Exit for Qat-Aegis: zero unsigned tokens
  accepted, kill-switch drill <60 s, demotion of any failing playbook.
- **State 3 — live Tier-1.** Only reversible playbooks execute automatically;
  Tier-2 remains behind FIDO2. Weekly adversarial campaigns demote failed
  playbooks to shadow until re-cleared by Agent 6.

## 5. Stop-rule ledger (adjusted)

| Boundary | Guardrail | Hard stop |
| --- | --- | --- |
| `Soter-PQC` | Zero IAM trust, WORM lock, hybrid PQC | Cross-account role, classical-only write, MTU fragmentation >0.5% |
| Telemetry / compute | Overflow buffer, token quota, SPIFFE signing | Unattested log accepted, drop >1%, quota >85% |
| Gate boundary | Signed token from Bermuth, fail-closed client | Unsigned or expired token accepted, kill-switch >60 s |
| Exceptions / canaries | 30-day TTL, 7-day renewal, 90-day rotation | Silent TTL expiry, FP >1%, recall <95% |

## 6. Day-1 checklist (deferred)

Not authorized yet. When authorized: initialize the five worktrees, stand up
physical custody, ship State 0, then cross-audit with Agent 6. Do not start
before CASMI (2026-12-14) closes and without an explicit slot decision.
