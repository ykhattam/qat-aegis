# Innovation assessment — Qat-Aegis (2026-12-08)

## Verdict

Qat-Aegis is currently a **reference architecture / integration pattern**, not
a scientific or patent-grade innovation. The individual components are mature
open-source tools and several of the central design ideas already have close
prior art. It can become a defensible innovation only by contributing a **new,
measurable method** plus **comparative evidence**. Code alone cannot do that.

## Prior art (checked 2026-12-08)

Full mechanism-level extraction, including Microsoft Agent Governance Toolkit,
OpenClause and the AIS calibration paper, is in `docs/PRIOR_ART.md`.

- **NVIDIA/Nomos** — OPA evaluation of proposed agent actions, signed single-use
  *Writ of Execution*, blast-radius checks, signed receipts
  (`github.com/NVIDIA/Nomos`). This is essentially the Zervan-Gate token model.
- **OpenClause** — default-deny OPA policies, human-in-the-loop approval,
  tamper-evident audit (`github.com/bturcanu/OpenClause`).
- **"Deterministic policy envelope"** is established terminology in 2026 agent
  governance (Clira, RPay, multiple write-ups), not a concept coined here.
- `X25519MLKEM768` is standardized in RFC 10024, not a new cryptosystem.
- OPA, OpenBao, Vector, Canarytokens, Tetragon/Falco are commodity tools.

## Dimensions and current status

| # | Dimension | Status | What is missing |
| --- | --- | --- | --- |
| 1 | Novel primitive / method | **MISSING** | No new algorithm or protocol. Best candidate: a custody-bound execution token with dual-source criticality agreement and two-sided canary calibration — needs a formal spec and demonstrated advantage. |
| 2 | Formal threat model | PARTIAL | Invariants exist, but no asset/adversary/assumption model or attack trees tying each invariant to a threat. |
| 3 | Adversarial evaluation | MISSING | No comparison against Nomos/OpenClause on a shared attack suite; no false-deny, false-allow or latency numbers. |
| 4 | Two-sided canary calibration (SBCF) | **TARGET ONLY** | No Poisson rotation implementation, no FP/recall curves, no published threshold. `<1% FP AND >95% recall` is an aspiration, not a result. |
| 5 | Dual-source criticality agreement | PARTIAL | Contract and tests exist; no defined conflict-resolution semantics or measured disagreement rate. |
| 6 | Reproducibility | PARTIAL | 53 local tests, pinned OPA checksum, but no one-command reproduction, seeds, artifact hashes for every component or container image. |
| 7 | Deployment evidence | MISSING | No WORM test-delete rejection, PQC MTU check, eBPF smoke test, <60 s kill-switch drill or 30-day shadow results. |
| 8 | Artifact maturity | PARTIAL | No LICENSE, no production signing key, Vector config is untested at runtime, CI cross-model review and Sigstore pinning not wired. |
| 9 | Publication / disclosure | MISSING | No paper, blog, arXiv preprint or independent review. |
| 10 | Practical validation | PARTIAL | Maps cleanly to Bermuth Phase 1 and Qat Lab hardening, but no pilot, customer or operational value measurement. |

## Path to a defensible claim

1. **Define the contribution.** Write a formal specification of one candidate
   method — e.g. *custody-bound execution with dual-source criticality
   agreement and two-sided deception calibration* — with precise semantics and
   a claim that is falsifiable.
2. **Make it measurable.** Implement Poisson canary rotation and the conflict
   protocol; produce FP/recall curves and thresholds under synthetic campaigns.
3. **Compare.** Run the same prompt-injection / log-injection /
   denial-of-wallet suite against Nomos and OpenClause. Report false-deny rate,
   false-allow rate, kill-switch latency and calibration recall with confidence
   intervals. A claim is only defensible if one metric is measurably better.
4. **Prove deployment.** Requires hardware and cloud authorization: WORM
   test-delete rejection, hybrid-PQC write without MTU fragmentation, eBPF
   smoke test, kill-switch drill, 30-day shadow results.
5. **Disclose and license.** Add a LICENSE, publish the artifact and results,
   and obtain independent review before using words like "novel" externally.

## Paradigm intake rule (2026-12-24)

Qat-Aegis already composes more paradigms than it has evidence for: signed
execution tokens, OPA policy evaluation, replay/rate state, dual-source
criticality, three-valued verdicts, redaction, per-source quarantine, signed
evidence bundles, OIDC/JIT TTL policy, split-conformal calibration, and
(spec-only) canaries, WORM, PQC, SPIFFE and eBPF. Adding another paradigm does
not close any of the ten gaps above; it widens the unmeasured surface.

A new paradigm earns a place in code only if **all three** hold:

1. It closes a named, unmet requirement in `APPLICATION_ROADMAP.md` Level 1 or
   `GATE0_RUNBOOK.md` — not a generic security capability.
2. It is falsifiably testable locally at $0 with synthetic data.
3. It displaces, or is measured against, an existing component on the same
   attack suite.

Otherwise it goes in `docs/PRIOR_ART.md` as a note, not into the runtime.

### The only two research tracks worth deepening now

- **Two-sided canary calibration on a benign corpus plus held-out attack
  traces** (gap #4): the single genuine novelty candidate. Current evidence is
  a Gaussian model study in `redteam/calibration.py`, not a measurement.
- **Comparative evaluation against a named baseline** (gap #3): run the same
  prompt-injection / log-injection / denial-of-wallet suite against Nomos or
  OpenClause and report FP, false-allow and latency with confidence intervals.

Both are local, zero-cost and evidence-generating. New frameworks, IDEs,
monitoring stacks, crypto schemes or policy languages are **deferred** until a
Level 1 pilot or Gate 0 unlock creates a concrete requirement.

## Bottom line

Steps 1–3 are local work I can help with. Step 4 needs your custody actions and
spend; step 5 needs your publication decision. Until at least one measured
comparative advantage exists, describe Qat-Aegis as a **reference architecture
with distinctive composition**, not as a true innovation.
