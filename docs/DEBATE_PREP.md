# Debate prep — TK conversation (2026-12-14)

Goal: **learn whether the problem is real**, not win an argument. Record his
objections verbatim and add them to `DEMAND_TEST.md`.

## What this signal means

He saw the message and wants to discuss it. That is interest, not validation.
Validation requires one of the pre-committed signals: unprompted problem
confirmation, a pilot request, or a budget/price signal.

## Likely challenges and honest answers

| Challenge | Honest answer |
|---|---|
| "Why not just use NVIDIA Nomos / AGT / OpenClause?" | We do use the same building blocks (OPA, short-lived identity, signed tokens). Qat-Aegis is the **human-custody + out-of-band archive** layer around them, not a replacement. The architecture is not novel — say so. |
| "Is post-quantum real or hype?" | `X25519MLKEM768` is a standard TLS 1.3 hybrid key exchange (RFC 10024). It addresses harvest-now-decrypt-later. It is **designed here, not deployed**; no custom crypto. |
| "Where is the money?" | There is no product or price yet. This is a zero-cost Personal Lab and a demand test. If nobody has the problem, it stays a portfolio artifact. |
| "If agents don't decide, what do they do?" | Agents generate and test code and propose actions. The gate and the human enforce. The agent's judgement is never the authority. |
| "Is $0 really $0?" | No spend so far. Hardware FIDO2 keys and the x86 fallback cost money; free-tier capacity is not guaranteed. Say "conditional $0/mo". |
| "You have no FIDO keys — isn't the core broken?" | Yes, Gate 0 is FAIL. Personal Lab Mode explicitly deviates and makes no compliance claim. |
| "Are the canary numbers proven?" | No. <1% FP and >95% recall are targets; conformal calibration is planned, not measured. Prior art (AIS paper) already has similar methods. |
| "What would make it credible?" | Either Gate 0 evidence (custody, WORM test-delete, PQC/MTU, kill-switch) or a measured comparison against a per-turn baseline. |

## Questions to ask him

1. What would you trust an agent to do without asking you first?
2. What has actually gone wrong with automation or scripts in your world, and what did it cost?
3. Would you accept hardware keys as a hard requirement, or is that a deal-breaker?
4. Is the post-quantum archive angle valuable to you, or a distraction from the real problem?
5. Would you test a two-week pilot with dev keys — and what would block that?

## Red lines

Do not say: deployed WORM/PQC/FIDO/SPIFFE, production-grade, compliant, novel,
patentable, zero data retention for cloud models, or that agents "check every
aspect of security" autonomously.

## After the conversation

- Write down his exact words, especially objections.
- Mark which pre-committed demand signals were met.
- If fewer than 3 problem confirmations: keep Qat-Aegis internal and stop.
- If confirmed: reopen Gate 0 only with keys, cloud authorization and a free slot.
