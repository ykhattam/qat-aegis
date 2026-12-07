# identity — Agent 2 (Tranche B local code done)

OpenBao 2.7.3 namespaces, cloud OIDC federation, SPIFFE/SPIRE workload
identity and the static-secret scanner.

Enforced CI rules: OIDC token lifetime <=15 min, JIT privileged access <=30 min,
and no commit containing high-entropy static strings. `.env` secrets are purged.

## Implemented

- `findings.py` — shared finding type with severity scores.
- `scanner.py` — high-entropy string detection plus known secret formats
  (AWS, GitHub, private keys, Slack, JWT, secret assignments). Values are never
  echoed; placeholders and `# pragma: allowlist secret` lines are ignored.
- `oidc_policy.py` — validates the 15-min OIDC and 30-min JIT ceilings.
- `tests/` — 14 stdlib unittest tests. Run:
  `python3 -m unittest discover -s identity/tests`

Cloud/OIDC integration and OpenBao provisioning remain human-gated and are not
implemented here.
