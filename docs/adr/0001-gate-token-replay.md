# ADR 0001 — single-use gate tokens and transform verdicts

Status: accepted (2026-12-08).

## Context

Prior art shows that a signed token alone is not sufficient: Nomos uses a
nonce-protected single-use Writ, and OpenClause requires an idempotency key for
exactly-once execution. Our original token had a `request_id` but no replay
protection, and the client returned only allow/deny.

## Decision

- Treat the signed `request_id` as the idempotency key. `ReplayCache` consumes it
  once per TTL and rejects reuse; the cache is optional so interop with the
  current Bermuth issuer remains green.
- `Decision` gains a `verdict` field: `allow`, `deny`, `require_approval`.
  Tier-2 actions without FIDO2 approval return `require_approval` instead of a
  plain denial, so an approval workflow can resume the same request.
- Replay consumption happens only after signature and invariant checks, and
  after the Tier-2 approval check, so a denial never burns the nonce.

## Consequences

- Callers must handle three verdicts, not two.
- Replay state is process-local; a shared store is needed for multi-process
  deployment (tracked in `docs/INNOVATION.md`, dimension 6).
- Bermuth has added `nonce`, `idempotency_key`, `blast_radius`, `rollback` and
  `risk_score` behind `EMIT_EXTENSIONS=False`. The client now accepts and
  validates them (`accept_extensions=True` by default), and an extension-mode
  token from Bermuth was verified to produce an `allow` verdict. The issuer
  flag remains off until deployment is ready to canary it.
