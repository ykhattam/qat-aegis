# audit — Agent 6 (Tranche B local code done)

Cross-model PR auditor and CI runner for Qat-Aegis. Blocks merge on any
S >= 5 finding. Bermuth's gate policies are audited in the Bermuth repository;
this runner verifies only what reaches Qat-Aegis.

## Implemented

- `ci_checks.py` — combines the identity scanner and OIDC policy check, prints
  findings without secret values, and returns exit 1 on `BLOCK`.
  - `python3 audit/ci_checks.py --root .` (self-scan currently PASS)
  - `python3 -m unittest discover -s audit/tests` (6 tests)
- Still to build: cross-model PR review wiring, Sigstore digest pinning checks
  and `tofu validate` invocation in CI.
