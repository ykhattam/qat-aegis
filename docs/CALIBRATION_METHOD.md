# Synthetic calibration study — 2026-12-14

Status: **model study**, not deployment evidence. No novelty claim.

## Question

Does accumulating deception signal across sessions improve detection recall at
the same false-positive rate, compared with a per-session detector? This is the
gap identified in the AIS paper (arXiv:2606.04141), which leaves cross-session
and tool-call-argument channels untested.

## Method

- Benign score per session: standard normal noise.
- Attack score per session: same noise plus a fixed effect `delta`.
- Threshold: split conformal at target `alpha = 0.01`, chosen as the
  `(n+1)(1-alpha)` order statistic of a held-out benign calibration set.
- `trials = 5000`, fixed seed 7, deterministic and reproducible.
- Per-session detector: alert if any session score exceeds the per-session
  threshold. Cumulative detector: alert if the sum across sessions exceeds a
  cumulative threshold calibrated the same way.

Run: `python3 redteam/calibration.py [--alpha A] [--sessions S] [--delta D]`

## Results

| Sessions | Attack delta | FP (cumulative) | Recall per-session | Recall cumulative |
|---|---|---|---|---|
| 3 | 1.5 | 0.0108 | 0.5356 | 0.6298 |
| 3 | 2.5 | 0.0108 | 0.9326 | 0.9784 |
| 5 | 2.0 | 0.0124 | 0.9166 | 0.9856 |

The false-positive rate stays near the 1% target. Cross-session accumulation
improves recall in every configuration tested, but the weak attack case still
misses roughly 37% of traces. Nothing here reaches the v4.1 `>95%` target
except under stronger, explicitly assumed attacker effects.

## What this does not prove

- No real canaries, honeytokens, logs or user behaviour were used.
- No tool-call argument channel and no adversarial distribution shift.
- Normal noise is a simplifying model; real false positives are heavy-tailed.
- No confidence intervals or held-out public benchmark.
- Not a comparison against Nomos, AGT, OpenClause or AIS implementations.

## Required to turn this into evidence

1. Benign corpus from redacted Qat Lab telemetry, plus held-out attack traces.
2. Format-matched canary generation with empirical distinguisher tests.
3. Tool-call argument inspection before dispatch, persisted across sessions.
4. Public attack suite (AgentDojo / InjecAgent / TensorTrust) with confidence
   intervals and a per-turn baseline.
5. Signed evidence bundles for every campaign result.

Until those exist, describe Qat-Aegis as a reference architecture with a
synthetic calibration model — not as a measured or novel deception system.
