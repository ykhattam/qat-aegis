# Demand test — Qat-Aegis / Qat Lab (2026-12-09)

Purpose: find out whether the value is demanded **before** spending money or
making claims that cannot be substantiated. This is discovery, not marketing.

## Two separate hypotheses

1. **Qat Lab** — on-prem, zero-persistence, Law-151 invoice extraction. This is
   safe to present as a real capability; it has a working product story.
2. **Qat-Aegis** — a local policy-gate prototype for agent actions. Present only
   as a **dev prototype / reference architecture**, never as a deployed control.

Do not bundle them into one "complete security platform" claim.

### Co-marketing boundary (2026-12-24)

Qat Lab and Qat-Aegis are **adjacent, not one product**. Three reasons:

1. **Promise conflict:** Qat Lab's headline guarantee is `Invoice Data Zero
   Persistence` — "no logs, cloud storage, or telemetry". Qat-Aegis Level 1
   produces a ledger and signed evidence bundles from invoice-derived events
   (amount, invoice number, risk score). Even with RIN/receiver ID stripped,
   that is persistence. Running the adapter on real client invoices would
   contradict Qat Lab's guarantee unless explicitly opt-in with consent.
2. **Different jobs and buyers:** Qat Lab is an on-prem Egyptian invoice
   extraction alpha for finance/ETA workflows (with a signed waiver and known
   Arabic-OCR limits); Qat-Aegis is a dev-only agent-action gate prototype for
   security/dev audiences.
3. **Maturity asymmetry:** Qat Lab has a working product story; Qat-Aegis has
   10 unmeasured innovation gaps and Gate 0 FAIL. Co-marketing would attach
   unverified security claims to a credible invoice tool.

Allowed: mention the adapter as an **optional, separate, consent-gated local
experiment** — never as part of Qat Lab's default pipeline or as a bundled
"complete security platform". Keep Qat Lab's zero-persistence guarantee intact
and unqualified.

**Website decision (2026-12-24):** Qat-Aegis uses the same "dark void brutalism"
design system as Qat Lab's site, but stays on its own domain
(`ykhattam.github.io/qat-aegis/`), not inside `qatlab.xyz`. Merging sites would
blur custody and privacy boundaries (Qat Lab's access form sends contact data
through Resend; Qat-Aegis is a dev-only prototype with a decision ledger) and
imply one product. Shared aesthetic, separate sites, neutral acknowledgement only.

## Allowed claims

- "Local prototype that gates agent actions with signed, single-use tokens."
- "Development-time checks: secret scanning, OIDC TTL policy, PII redaction,
  signed evidence bundles."
- "Zero-cost, self-hosted, runs on a laptop; no cloud dependency."
- "Open-source reference architecture, actively documented with known gaps."

## Disallowed claims (no evidence exists)

- FIDO2 custody, WORM immutability, PQC channel, SPIFFE identity, zero IAM trust.
- CGSA / DPE / Soter-PQC compliance, production Tier-1 autonomy, <60 s kill-switch.
- SOC 2 / GDPR / Law-151 security compliance for Qat-Aegis.
- "Zero data retention" for any cloud model. SubQ Savant, for example, is
  no-training but **retains requests and may review them**.
- Any "first", "novel", "patentable" or "benchmark-beating" language.

## Outreach message template

> I'm testing whether this problem is real before building further. I have a
> local prototype that gates agent actions with signed, single-use tokens and
> keeps a tamper-evident decision ledger. It is dev-only — no production
> custody or compliance claims. Would a 15-minute call to talk about how you
> currently approve or stop agent actions be useful?

## Five questions

1. What autonomous actions does your workflow take today, and who approves them?
2. What has actually gone wrong, and what did it cost?
3. What do you use now — manual review, code review, a vendor tool, nothing?
4. If a local gate existed, would it change a decision or just add a step?
5. Would you run a 2-week pilot with a developer key? What would block that?

Record answers verbatim. Do not lead with architecture.

Log verbatim answers and score every conversation in `docs/DEMAND_SCORECARD.md` (single source of truth, currently 0/10).

## Success criteria (pre-committed)

- 10 conversations, at least 3 unsolicited "we have this problem" confirmations.
- At least 1 concrete 2-week pilot request.
- At least 1 price or budget signal (even "we would need to justify $X").
- If fewer than 3 confirmations: keep Qat-Aegis internal/portfolio; do not market.

## Constraints

- No paid ads, no hardware, no cloud account, no `tofu apply`.
- CASMI closes 2026-12-14 — cap outreach at a few targeted messages this week.
- Do not publish repo code before adding a `LICENSE`. **Satisfied 2026-12-24:**
  MIT `LICENSE` added, repo published at `ykhattam/qat-aegis` (public) with
  Pages serving `/docs`. This is documentation publication only, not a product
  launch or evidence of demand.
- GGA still owns the Q1 2027 slot; this test must not consume that time.
