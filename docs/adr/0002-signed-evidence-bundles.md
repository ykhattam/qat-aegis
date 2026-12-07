# ADR 0002 — signed evidence bundles for `Soter-PQC`

Status: accepted (2026-12-08).

## Context

OpenClause ships Ed25519-signed evidence bundles with an embedded public key and
an independent verifier; Nomos uses a hash-chained signed ledger; AGT maps
compliance evidence to OWASP/NIST/EU AI Act. Our WORM archive stores logs but
had no portable proof object.

## Decision

- `audit/evidence.py` produces a bundle with `schema_version`, `document`,
  `signed_at`, `signature` (base64 Ed25519) and `public_key` (hex).
- The signature covers the canonical `document` + version + timestamp.
- Verification works with the embedded key or a supplied key, so a third party
  can verify without trusting the archive.
- CLI: `python3 audit/evidence.py sign input.json out.json` and
  `verify out.json`. Ephemeral dev keys emit a warning; production keys must
  come from HSM/KMS.

## Consequences

- Evidence is portable and independently verifiable, which strengthens the
  Bermuth attestation story.
- Hash chaining across bundles and WORM retention-lock proof are still open and
  are tracked in `docs/DECOMPOSITION.md`.
