# identity — Agent 2 (not started)

OpenBao 2.7.3 namespaces, cloud OIDC federation, SPIFFE/SPIRE workload
identity and the static-secret scanner.

Enforced CI rules: OIDC token lifetime <=15 min, JIT privileged access <=30 min,
and no commit containing high-entropy static strings. `.env` secrets are purged.
