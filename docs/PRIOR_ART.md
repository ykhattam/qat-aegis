# Prior-art innovation survey — closest similar projects (2026-12-08)

"All" innovations is not literally enumerable; this is a curated extraction of
the mechanisms that matter to Qat-Aegis, from the four closest project clusters
found on 2026-12-08. Each item is an innovation *in that project*, followed by
what Qat-Aegis should adopt or avoid claiming as its own.

## 1. NVIDIA Nomos — authorization kernel

Source: `github.com/NVIDIA/Nomos` (README, docs/architecture, docs/index).

| Innovation in Nomos | Detail | Transfer to Qat-Aegis |
| --- | --- | --- |
| Four independent enforcement layers | OPA front-door deterministic rules → optional packaged-file code review → 3-member LLM council (command integrity, environment isolation, blast containment) with optional debate → sandboxed executor with its own tool whitelist, path restrictions and blocked patterns | Qat-Aegis has one gate token; add executor-side recheck and a second deterministic layer |
| Signed single-use Writ of Execution | Ed25519 signature, nonce-protected, time-bounded, pins exact command, working directory and packaged files | **Gap:** our token has no nonce/replay cache and pins no command bytes |
| Separation of trust domains | Approval and execution are separate; the executor holds tool credentials and refuses anything without a valid writ | Matches CGSA custody split — strongest alignment with Qat-Aegis |
| Required blast radius + rollback | State-changing commands are denied unless the request states blast radius and rollback | **Gap:** no `blast_radius` / `rollback` fields in our contract |
| Hash-chained signed ledger | Every submission, vote, mint, execution and verification step recorded | Our WORM archive has no hash chain yet |
| Certified evidence verification | Signed evidence becomes `certified_evidence` eligible for downstream use | Maps to Bermuth attestation story |
| Role-scoped identities + rotation | `readonly`/`developer`/`operator`/`admin`; token hashing at rest, rotation, disable | Complements our OIDC/JIT policy |
| Fail closed on timeout/429 | Slow or rate-limited council response denies rather than allows | Our client fails closed; issuer should do the same for dependency failures |
| Multi-council router / pluggable transports | MCP over Streamable HTTP, gRPC, custom OPA policies at deployment | Alternative to our single Bermuth gate |

## 2. Microsoft Agent Governance Toolkit (AGT) — full governance stack

Source: `github.com/microsoft/agent-governance-toolkit` (README, specs, package list).

| Innovation in AGT | Detail | Transfer to Qat-Aegis |
| --- | --- | --- |
| Deterministic fail-closed policy runtime | `agent-control-spec` with Rust core, stateless verdicts including **transform**, not just allow/deny | Our gate is binary allow/deny; add sanitize/require-approval verdicts |
| Identity mesh | SPIFFE/DID/mTLS, trust scoring, delegation chains | Directly relevant to our SPIFFE workload identity plan |
| Four privilege rings | Execution sandboxing with graduated privilege | Maps to our Tier-1/Tier-2 containment |
| SRE layer | Kill switch, SLOs, error budgets, chaos testing, circuit breakers | Our kill-switch drill and flood test are the start of this |
| MCP security gateway | Tool poisoning, drift monitoring, typosquatting, hidden-instruction scanning | Not covered by Qat-Aegis at all |
| Formal specs + conformance tests | 10 RFC 2119 specs, 992 conformance tests, 29 ADRs | Our project has 53 unit tests but no formal spec/ADR set |
| PromptDefense evaluator | 12-vector prompt injection audit | Replaces our ad-hoc redteam fuzz cases |
| Shadow AI discovery | Finds unregistered agents across processes/configs/repos | Out of scope, but relevant if the estate grows |
| Hypervisor | Execution audit, delta engine, in-memory commitment tracking, command denylist | Useful for Tier-1 playbook execution |
| Standards mapping | OWASP Agentic Top 10, NIST AI RMF, EU AI Act, SOC 2 | Evidence for Bermuth's underwriting story |

## 3. OpenClause — tool-call governance gateway

Source: `github.com/bturcanu/OpenClause` (README v0.5, API reference).

| Innovation in OpenClause | Detail | Transfer to Qat-Aegis |
| --- | --- | --- |
| Default-deny OPA + risk-scored approval | `risk_score` 0–10 routes to allow/deny/approve; tenant-scoped approvers | Our Tier-2 human gate should be risk-driven, not a fixed action list |
| Idempotency keys → exactly-once | `idempotency_key` required; duplicate requests return the same result without re-executing | **Gap:** our token has `request_id` but no replay/exactly-once guarantee |
| Policy versions with diff/rollback + simulation | Tenant rule builder can simulate before enforcing and roll back | Add to Bermuth `gate/policy` workflow |
| Tamper-evident evidence | Per-tenant SHA-256 hash chain; Ed25519-signed evidence bundles with embedded public key, verified by CLI | Strong model for `Soter-PQC` archive evidence |
| Deny-spike alert worker | Tenant alert rules and notification routing on denial spikes | Maps to our telemetry quarantine and false-positive control |
| Session/trace attribution | `session_id`, `trace_id`, user/agent labels on every event | Our token has `request_id` only |
| Strict request schema | Required fields, 64 KB params, 2 KB resource, lowercase action regex, schema version | Our JSON Schema should adopt explicit limits and versioning |
| API key lifecycle | One-time raw key display, rotation, primary switch, expiry, revocation | Matches our key-rotation Tier-1 playbook |
| Local bridge for local models | OpenAI-compatible governed seam, MCP stdio/HTTP | Could connect our local SLM triage |

## 4. AIS / "Caught in the Act(ivation)" — academic deception calibration

Source: arXiv:2606.04141 (2026-06-02), UCSC; Agentic Immune System prototype.

| Innovation in the paper | Detail | Transfer to Qat-Aegis |
| --- | --- | --- |
| Three-level detection | Pre-output activation probe (CIFT), calibrated honeytokens (DP-Honey), cumulative multi-turn leakage budget (Nimbus) | Our SBCF only has canary chains with a target FP/recall; no cumulative accounting |
| Differentially private honeytoken generation | Format-specific character bigram models + Laplace noise; empirical distinguisher tests | Our fake IAM keys are static templates |
| Split conformal prediction | Threshold chosen from held-out benign nonconformity scores; coverage 0.998 at target 0.99, no hand tuning | Direct prior art for our "<1% FP" target — we should adopt conformal calibration rather than invent a threshold |
| Canary accounting formula | `Pr(detect) = k/(m+k) * (1-beta)` up to benign FP alpha; k canaries vs m real credentials | Gives our recall target a defensible model |
| Cumulative leakage budget | InfoNCE-based per-turn score; warn at 0.9B, sanitize, block at 1.0B; 0.90 detection on synthetic low-rate attacks vs 0.06 honeytoken baseline | Novel candidate for us **only if** extended across sessions and tool-call arguments |
| Honest limitations | Small in-house suite, white-box requirement, lower bound not certified, tool-argument channel is a blind spot | Our differentiation opportunity: tool-call argument and cross-session accounting |

## 5. Smaller but relevant signals

- **Clira** — "human approval on every action", deterministic policy envelope outside the LLM loop.
- **RPay recovery agent** — two-stage safety architecture with 11 hard deterministic rules.
- **AgentDojo / InjecAgent / BIPIA / TensorTrust** — public prompt-injection benchmarks usable for our comparative evaluation.
- **Honeypots for AI Agent Insider Threats** (arXiv:2610.26664) — tripwire plus "incrimination" as a deception goal.
- **Honeyquest for LLMs** (arXiv:2606.21037) — 21-model study of whether agents recognise and still exploit traps.

## What Qat-Aegis can still credibly claim

1. **Human-only physical custody** — hardware FIDO2 keys and cloud provisioning held exclusively by a human custodian while agents generate all code. None of the above assign hardware authority to a constrained human role.
2. **Out-of-band archive with zero cross-account IAM trust + WORM + hybrid PQC channel** — not covered by the governance projects.
3. **Dual-source asset criticality agreement** — cloud tags plus independent identity metadata must agree; closest prior art is Nomos blast radius and AGT identity mesh, but not a dual-source agreement invariant.
4. **Cross-session, tool-argument deception calibration** — AIS explicitly leaves both as blind spots. A measured extension here would be a real contribution.
5. **$0/mo deployment envelope** — operational differentiation, not scientific novelty.

## Highest-value adoptions (cheap, concrete)

1. Add `nonce` + single-use replay cache to the gate token (Nomos).
2. Add `blast_radius` and `rollback` as required fields (Nomos).
3. Add `idempotency_key` and exactly-once execution semantics (OpenClause).
4. Replace fixed Tier-2 action list with `risk_score`-driven routing (OpenClause).
5. Add policy simulation, version diff and rollback for Rego bundles (OpenClause).
6. Add signed evidence bundles with embedded public key and a verifier CLI (OpenClause/AGT).
7. Add transform verdicts — sanitize / require-approval — not just allow/deny (AGT).
8. Add a formal spec + conformance-test set and ADRs (AGT).
9. Adopt conformal calibration for the canary FP target, then extend to cross-session and tool-argument leakage accounting (AIS).

## Adoption status (2026-12-08)

- **Done locally:** nonce/replay (using `request_id` or signed `nonce`),
  `blast_radius`/`rollback` acceptance, `risk_score` routing, transform
  verdicts and signed evidence bundles with verifier CLI.
- **Prepared but not enabled:** Bermuth's `EMIT_EXTENSIONS` flag. The Qat client
  accepts the extension fields; an extension-mode token was verified to be
  accepted. Flip the issuer flag only as a canary after both sides deploy.
- **Still open:** shared replay store, ADR/spec discipline expansion, MCP
  gateway checks, conformal calibration data, and any novelty claim requiring
  measured comparison.

Items 1–5 are local code work; 6–9 need design and, for 9, measured data.
