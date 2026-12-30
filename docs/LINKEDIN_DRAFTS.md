# LinkedIn discovery drafts (2026-12-30)

Status: **drafts only — nothing posted.** No LinkedIn integration or credentials
exist in this environment; the owner must publish manually.

Rules: `docs/DEMAND_TEST.md`, `docs/DEMAND_SCORECARD.md`, `docs/MARKETING_RULES.md`,
`docs/MARKETING_DISSECTION.md` (CONDITIONAL GO for separate discovery; STOP on
combined promotion, joint videos, paid ads).

Publish **one track at a time, on different days**, never as one combined pitch.
Log every reply verbatim in `docs/DEMAND_SCORECARD.md` (initials only, no PII).

---

## Post 1 — Qat Lab Alpha (publish first)

> I'm looking for 10 honest conversations with people who review Egyptian
> e-invoices.
>
> I built an on-premises invoice-extraction Alpha (Qat Lab) that processes
> invoices in volatile memory only, checks 14% VAT with exact Decimal arithmetic,
> and emits validated JSON for human review — no cloud inference, no stored
> documents, no ETA submission.
>
> What's validated: English/Latin text PDFs and Arabic-Indic numerals.
> What's **not** validated: Arabic-language OCR. If that's your workflow, I'll
> tell you up front before any pilot. Human review is mandatory and pilot access
> uses a signed waiver.
>
> If you work in finance, accounting or ETA operations, I'd value 15 minutes on:
> 1. What happens today between extracting an invoice and posting it?
> 2. What has actually gone wrong, and what did it cost?
> 3. Would a zero-persistence local tool change a decision, or just add a step?
>
> Not selling anything yet — testing whether the problem is real before building
> further. Comment or DM and we'll set up a call.
>
> https://www.qatlab.xyz

Claim check: matches `platforms/qat-lab/README.md:3-16` and
`platforms/qat-lab/docs/KNOWN_LIMITATIONS.md:3-24`; no combined pitch, no
compliance/security claims beyond documented Alpha scope, no paid ads.

---

## Post 2 — Qat-Aegis prototype (HOLD; separate day, never with Post 1)

> I'm testing whether a specific developer problem is real.
>
> I have a local prototype (Qat-Aegis) that gates agent actions with signed
> single-use tokens, three-valued verdicts (allow / require_approval / deny),
> redacted telemetry and independently verifiable decision evidence. It runs on
> a laptop at zero cost, MIT licensed.
>
> To be clear about what it is **not**: a dev prototype only — no hardware FIDO2
> custody, no deployed control, no WORM/PQC/SPIFFE, no compliance claims, no
> production autonomy. 95 local tests pass and 16/16 synthetic self-attack probes
> held, all on synthetic data.
>
> If you build agent tooling, I'd value 15 minutes on: which actions do you let
> an agent take without asking, who approves the rest, and what has actually gone
> wrong?
>
> Not selling. Looking for 10 conversations before deciding whether to build
> further.
>
> https://ykhattam.github.io/qat-aegis/

Claim check: allowed claims in `docs/DEMAND_TEST.md:15-21`; Gate 0 FAIL disclosed
(`docs/PERSONAL_MODE.md:23-34`); no Qat Lab bundling.

---

## Excluded for now

- **Bermuth Vector:** PAUSE — private repo, no `LICENSE`, 0 conversations
  (`docs/MARKETING_DISSECTION.md` appendix).
- **Combined "security platform" post, videos, paid boosts, novelty/compliance
  claims:** blocked by `docs/DEMAND_TEST.md:23-30` and
  `docs/MARKETING_DISSECTION.md` verdict.
