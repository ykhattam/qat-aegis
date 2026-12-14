# redteam — Agent 5 (not started)

Isolated Docker twin and adversarial campaigns: multi-hop canary chains, fake
IAM honey-keys, prompt-injection payloads, malformed requests and
denial-of-wallet floods. At least 25% of cases target the gate **contract**
(token forgery, expiry, wildcard target), but the gate implementation itself
lives in Bermuth `gate/` — this directory only exercises the client boundary.

Never touches production control planes. Calibration target: <1% operational FP
and >95% synthetic multi-hop recall.

## Implemented (Tranche C)

- `flood_sim.py` — deterministic noisy-source flood against the telemetry
  quarantine buffer. Current run: 2,090 events, 0 dropped, drop rate 0.0%
  (gate <1% PASS). CLI: `python3 redteam/flood_sim.py`.
- `tests/` — 9 tests covering flood behaviour and synthetic calibration.
- `calibration.py` — split-conformal study comparing per-session vs cumulative
  cross-session detection at a 1% FP target. See `docs/CALIBRATION_METHOD.md`.
  Results are synthetic, not deployment evidence.

Canary-chain FP/recall calibration has not been implemented yet. See
`STAGING_PLAN.md` for the accepted, deferred staging-twin design.
