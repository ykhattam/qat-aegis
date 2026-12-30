# Deep Dissection — Marketing strategies (Qat Lab + Qat-Aegis)

Date: 2026-12-28 · Track: B (product) · Owner slot: **GGA owns Q1 2027** (Qat-Aegis does not consume it)
Protocol: `docs/research/DEEP_DISSECTION_PROTOCOL.md` · Question bank: `docs/research/ADVANTAGE_QUESTIONS.md`
Scope: marketing readiness and promotion strategy for Qat Lab, Qat-Aegis and their boundary. Bermuth Vector is a separate project/owner and is not marketed here. Paths beginning `platforms/` are relative to `projects_dev/`.
Owner decision (2026-12-30): **keep each project alone** — strict one-project-per-post separation; the combined status/trailer draft (Post 3, `linkedin-trailer.png`) is withdrawn.

## Verdict

**CONDITIONAL GO** — for *separate, honest discovery* only. **STOP** on combined/all-forms promotion, joint videos, paid ads and new paradigms until demand signals exist.
Reason with evidence: `docs/DEMAND_SCORECARD.md:3` records **0 / 10 conversations logged** and TK's feedback pending; everything else (claims, aesthetics, licensing, channel separation) is verified GREEN at `f52f61f`.

Kill-switch (Track B): clean stop with zero spend and zero sunk calendar? **PASS** — `docs/DEMAND_TEST.md:90-91` forbids paid ads, hardware and cloud; both sites are static Pages/public repo already committed; stopping promotion requires no cleanup.

**Score AND rank:** marketing-readiness **8/10** (claim honesty 2, visual coherence 2, licensing 2, channel separation 2, demand evidence 0); demand **0/10** conversations. Portfolio **rank: UNKNOWN** — no cross-project marketing metric exists; do not convert a high readiness score into a rank.

---

## Phase 0 — Identity, slot & reward reality
| Question (bank ref) | Evidence (command + snapshot / file:line) | Status |
|---|---|---|
| What is this, who owns the slot? (§1.1) | `README.md:3` v1.0-PERSONAL; `README.md:62` GGA owns Q1 2027; `RELEASE.md:54-56` not a sellable security product | PASS |
| Is the reward real / active? (§3 B8) | `docs/DEMAND_SCORECARD.md:3,12-16` 0 conversations, 0 confirmations, 0 pilots, 0 price signals; TK unrecorded | UNKNOWN |

## Phase 1 — Measured baseline & exact parity
| Question (bank ref) | Evidence | Status |
|---|---|---|
| Exact evaluator reproduced locally? (§3 B2) | `bash scripts/final_check.sh` → `FINAL CHECK: PASS` (96 tests, CI no findings) at `f52f61f`; `python3 redteam/self_attack.py` → `16/16`; forensic `[VERDICT] GREEN` | PASS |
| Output spec & scoring horizon? (§3 B3/B4) | `docs/DEMAND_TEST.md:82-87` pre-committed thresholds (10 conversations, ≥3 confirmations, ≥1 pilot, ≥1 price signal) | PASS |
| Our measured best — score AND rank (§1.4) | Readiness 8/10, demand 0/10; rank UNKNOWN (no comparator) | NOT MEASURED |

## Phase 2 — Frontier & winner dissection
| Question (bank ref) | Evidence | Status |
|---|---|---|
| Public frontier / visual & positioning reference (§1.2) | Qat Lab `platforms/qat-lab/web/index.html:40-54` tokens + `assets/linkedin-banner.png`; Aegis aligned in `docs/SITE.md:3-9` and `docs/assets/og-preview.png`; prior art in `docs/INNOVATION.md:11-24` (Nomos, OpenClause, AGT, AIS) | PASS (bounded sweep) |
| Field-relative gap (§2) | No quantified competitor marketing benchmark; `docs/INNOVATION.md:5-9` = reference architecture, not defensible innovation | UNKNOWN |

## Phase 3 — Adversarial falsification
| Attack tried (bank ref §1.3) | Result / failed attempt | Status |
|---|---|---|
| Claim inflation (novelty / compliance / custody) | Forensic RED at `69f8217` found `README.md:6,9-12,64`, `docs/index.html:43`, `RELEASE.md:56`; all fixed, re-audit GREEN; residual `docs/DECOMPOSITION.md:5` "novel project" and `runtime/loop.py:92-93` raw criticality fixed at `f52f61f` | PASS (survived after fixes) |
| Bundled-platform / zero-persistence contradiction | `docs/DEMAND_TEST.md:15-36` blocks joint pitch; Aegis ledger vs Qat Lab zero-persistence; separate sites and templates enforced in `docs/MARKETING_RULES.md:7-15` | PASS |
| PII / secret leakage in marketing artifacts | `identity/scanner.scan_tree` → 0 findings; 20 9/14-digit runs all synthetic (`00000000x`, `123456789`); site assets synthetic | PASS |
| Demand illusion ("site live = demand") | Falsified: `docs/DEMAND_TEST.md:92-95` labels publication documentation-only; `docs/DEMAND_SCORECARD.md:3` 0/10 | PASS (thesis survives: marketing is not validated) |

## Phase 4 — Unknown ledger (one hypothesis + one test each)
**Single hypothesis:** the binding constraint on promotion is *unvalidated demand*, not aesthetics, fonts, claims compliance or paradigms.
**One test:** grep the demand artifacts and git history for any recorded conversation signal → `docs/DEMAND_SCORECARD.md:3,12-16` = 0/10, TK pending; `docs/MARKETING_RULES.md:3` = no outreach launched. **Outcome: hypothesis supported; UNKNOWN remains real demand.**

| UNKNOWN | Specific source or command that closes it | Test / outcome |
|---|---|---|
| Is the invoice-extraction problem demanded? | 10 Qat Lab Alpha conversations logged verbatim in `docs/DEMAND_SCORECARD.md` | NOT MEASURED (0/10) |
| Is the agent-action-gate problem demanded? | 10 Aegis conversations + TK verbatim row | NOT MEASURED (0/10) |
| Would anyone pay / run a 2-week pilot? | Pilot + price signal flags in scorecard | NOT MEASURED |
| Comparative marketing advantage vs Nomos/OpenClause | Shared attack suite with FP/false-allow/latency CIs (`docs/INNOVATION.md:41-52`) | NOT MEASURED |

## Phase 5 — Constraints, compliance & durability
| Constraint (bank ref) | Measured / verified | Status |
|---|---|---|
| Cost / compute / quota (§1.5) | Static Pages + local Python only; `$0` spend; `docs/DEMAND_TEST.md:90` no ads/hardware/cloud | PASS |
| Rules / ethics / IP / privacy (§1.8) | `LICENSE:1` MIT; Qat Lab waiver `platforms/qat-lab/web/waiver/qat-lab-alpha-pilot-waiver.pdf`; Aegis `docs/PERSONAL_MODE.md`; no external font egress (`docs/SITE.md:6`) | PASS |
| Continuity when laptop is off (§1.5) | GitHub Pages live (`https://ykhattam.github.io/qat-aegis/`, HTTP 200 verified 2026-12-24); Qat Lab served via Cloudflare Pages | PASS |
| Claim hygiene | `docs/DEMAND_TEST.md:23-30`, `docs/MARKETING_RULES.md:40-48` disallowed list intact after forensic GREEN | PASS |

## Top 1–3 winning leads (ranked: leverage vs risk)
| Rank | Lead | Leverage | Risk | Evidence |
|---|---|---|---|---|
| 1 | **Qat Lab Alpha discovery** with finance/ETA buyers via the separate template | Highest: real product story, waiver and zero-persistence already exist; does not depend on Aegis | Arabic OCR unvalidated → must disclose up front | `platforms/qat-lab/docs/KNOWN_LIMITATIONS.md:3-14`; `docs/DEMAND_SCORECARD.md:59-65` |
| 2 | **Record TK's verbatim debate** and score it with the five problem questions | Converts existing interest into first data point at $0; non-technical view is valid for demand, not architecture | Risk of treating politeness as confirmation | `docs/DEBATE_PREP.md:25-43`; `docs/DEMAND_SCORECARD.md:50-54` |
| 3 | **Aegis dev-prototype discovery** with builders via the five questions | Tests whether the gate problem exists before any Gate 0 spend | Gate 0 FAIL → no production pilot can be offered | `docs/DEMAND_TEST.md:62-78`; `docs/PERSONAL_MODE.md:23-34` |

## Single highest-leverage research question
> Do finance/ETA operators and agent-builders independently confirm the problem, request a pilot, and name a budget — before any further design, video or deployment work?

## The one finite, scored rep (mandatory stopping condition)
> Fill **10 scored conversation blocks** in `docs/DEMAND_SCORECARD.md` (including TK's verbatim row), each with exact quotes and Y/N flags for confirmation, pilot request and price signal. **Stop at the 10th row.** Pass threshold: ≥3 unsolicited confirmations, ≥1 pilot request, ≥1 price signal. If confirmations <3 → `Qat-Aegis = STOP` (internal/portfolio), Qat Lab Alpha discovery continues on its own. No combined pitch, videos, ads, redesigns or new paradigms before that tally.

## If STOP — next slot owner
> Not applicable: current verdict is CONDITIONAL GO. If Aegis hits STOP at <3 confirmations, Qat Lab Alpha discovery owns the freed attention; GGA still owns Q1 2027.

---

## Appendix — Bermuth Vector (separate third track, 2026-12-28)

**Verdict: PAUSE on external promotion.** Not to be marketed *with* Qat Lab or Qat-Aegis as one offer.

Evidence (`platforms/bermuth-vector/`):
- `README.md:45-58` — Phase 1 local Rust/Axum guardrail proxy + read-only Zervan-Gate issuer, client retains final halt authority; 44 Rust tests, 19 issuer tests, OPA v1.23.0 11/11, `EMIT_EXTENSIONS=false`.
- `README.md:60-87` — 2026-12-26 local verification closed OPA runtime activation (`opa run --verification-key`) and strict JSON Schema vs real local SLM output (6/6 valid with GBNF, 0/6 without).
- `README.md:89-95` — still unverified: production key/KMS/HSM, Rust proxy ↔ Python issuer integration (design only), shared rate/replay state (design only), v2 extension mirror; **no operating MGA, issued policies, or ILS/CAT tranches — Phase 1 is SaaS observability only**.
- `gh repo view ykhattam/bermuth-vector --json visibility,licenseInfo` → `{"licenseInfo":null,"visibility":"PRIVATE"}`.
- No demand-test scorecard, no recorded conversations, no public site or brand assets.

**Readiness score: 5/10** (claim honesty 2, visual coherence 0 — no public brand/site, licensing 0 — private + no LICENSE, channel separation 2, demand evidence 0). **Rank: UNKNOWN** (no comparator).

**Allowed:** separate discovery with API-gateway / security-engineering leads on the Phase 1 guardrail proxy; neutral acknowledgement of the Zervan-Gate interop contract with Qat-Aegis; shared visual family only if a public site is ever authorized.
**Forbidden:** combined "Qat Lab + Aegis + Bermuth security platform" pitch; claiming Bermuth protects Qat Lab in production; MGA / parametric underwriting / ILS-CAT / production SaaS or KMS/HSM claims; publishing code before a LICENSE and visibility decision.

**Single highest-leverage question for Bermuth:** do API-gateway operators want deterministic guardrails and signed proof headers badly enough to run a Phase 1 pilot?
**Rep:** unchanged — this appendix adds **no** conversations to the one finite 10-conversation rep above; Bermuth stays PAUSE until its own LICENSE/visibility decision and a separate discovery track.
