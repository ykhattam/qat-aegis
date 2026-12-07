# ADR 0003 — conformal canary calibration as the novelty candidate

Status: proposed (2026-12-08).

## Context

Qat-Aegis's SBCF target (<1% false positives AND >95% synthetic recall) is not
unique. The AIS paper (arXiv:2606.04141) already uses differentially private
honeytoken generation with split conformal prediction, canary accounting
`k/(m+k)(1-beta)`, and cumulative multi-turn leakage scoring. It explicitly
leaves two blind spots: credentials passed in **structured tool-call
arguments**, and **cross-session** attacks that reset the budget.

## Decision (proposed)

1. Do not invent a new threshold heuristic. Adopt split conformal calibration
   on a held-out benign set to set the FP-controlled threshold.
2. State the canary accounting formula explicitly in the method spec; report
   both alpha (benign FP) and beta (miss rate) rather than a single recall number.
3. Claim novelty only for the extension: cumulative deception calibration that
   persists **across sessions** and inspects **tool-call arguments before
   dispatch**. A claim is defensible only with measured comparison against the
   per-turn / single-session baseline on a public benchmark suite.

## Consequences

- Requires a benign calibration corpus and an adversarial suite; neither exists
  yet in this repo.
- Requires deployment state outside a single process, so this depends on the
  shared-state work tracked in `docs/INNOVATION.md`.
- Until measured, SBCF remains a target, not a result.
