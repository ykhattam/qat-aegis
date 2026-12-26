# Demand-test scorecard (2026-12-26)

Status: **0 / 10 conversations logged.** TK's debate feedback is still pending
verbatim. No outreach, ads, videos or pilots were launched from this document.

Rules: `docs/DEMAND_TEST.md`, `docs/MARKETING_RULES.md`. Never log real names,
emails or company identifiers — use initials or an anonymous label only.

## Pre-committed success criteria

| Signal | Threshold | Current |
| --- | --- | --- |
| Conversations | 10 | 0 |
| Unsolicited "we have this problem" confirmations | >= 3 | 0 |
| Concrete 2-week pilot requests | >= 1 | 0 |
| Price / budget signals (even "we would need to justify $X") | >= 1 | 0 |

Decision rule: **fewer than 3 confirmations → keep Qat-Aegis internal/portfolio;
do not market it.** Qat Lab Alpha discovery is tracked separately and may
continue on its own.

## Two separate tracks — do not merge

| Track | Who | What to ask | What to disclose up front |
| --- | --- | --- | --- |
| **Qat Lab Alpha** | Finance / ETA operations | Invoice extraction, human review, data custody, Arabic invoices | Alpha Phase 1; English/Latin text PDFs validated; Arabic OCR unvalidated; zero persistence; no ETA submission; signed waiver |
| **Qat-Aegis prototype** | Builders / security leads | Which agent actions run autonomously, who approves them, what went wrong | Local dev prototype / reference architecture; Gate 0 FAIL; simulated actions; no FIDO2/WORM/PQC/SPIFFE/compliance |

Any adapter between them is an **optional, separate, consent-gated local
experiment**, never a Qat Lab feature.

## Conversation log (verbatim, no PII)

Copy a block per conversation. Record exact words, not summaries.

```text
# __  | Track: [Qat Lab Alpha | Qat-Aegis] | Date: ____ | Label: ____

Q1 autonomous actions / who approves: "<verbatim>"
Q2 what went wrong / cost:             "<verbatim>"
Q3 current alternative:                "<verbatim>"
Q4 would a local gate change a decision or add a step: "<verbatim>"
Q5 2-week pilot / blockers:            "<verbatim>"

UNSOLICITED CONFIRMATION: [Y/N] quote: "<verbatim>"
PILOT REQUEST:            [Y/N] quote: "<verbatim>"
PRICE / BUDGET SIGNAL:    [Y/N] quote: "<verbatim>"
```

### TK (debate prep — 2026-12-14, feedback pending)

```text
Track: Qat-Aegis (mixed discussion)
Verbatim objections and answers: <to be filled exactly as spoken>
UNSOLICITED CONFIRMATION: [ ]  PILOT REQUEST: [ ]  PRICE SIGNAL: [ ]
```

## Outreach templates (separate, one topic each)

**Qat Lab Alpha** (finance / ETA):

> I'm testing whether this problem is real before building further. I have an
> on-premises invoice-extraction Alpha that keeps invoice data in volatile
> memory only and validates 14% VAT deterministically, with mandatory human
> review and no ETA submission. Phase 1 is validated for English/Latin text
> PDFs; Arabic OCR is not yet validated. Would a 15-minute call about how you
> currently review and post invoices be useful?

**Qat-Aegis** (builders / security):

> I'm testing whether this problem is real before building further. I have a
> local prototype that gates agent actions with signed, single-use tokens and
> keeps a tamper-evident decision ledger. It is dev-only — no production
> custody or compliance claims. Would a 15-minute call to talk about how you
> currently approve or stop agent actions be useful?

Do not lead with architecture. Do not send both templates in one message or as
one combined pitch. No paid ads, no hardware spend, no GGA Q1 slot time.
