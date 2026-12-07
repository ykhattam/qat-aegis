# gate-client — adapter to Bermuth Zervan-Gate

Client-only boundary. No Rego, GBNF, JSON Schema or policy bundle is authored
here; the gate is owned by `platforms/bermuth-vector/gate/`.

Required behavior:

- Send `{action, target, criticality_cloud, criticality_identity, ttl, request_id}`.
- Accept a token only if the signature verifies, TTL is live, `target != "*"`,
  `count <= 1`, and both criticality sources agree.
- Fail closed on unsigned/malformed/expired tokens; route Tier-2 actions to
  FIDO2 human approval regardless of token.
- Reject replays: the signed `request_id` is single-use via `ReplayCache`.
- Return a three-valued verdict: `allow`, `deny`, `require_approval`.

Files:

- `gate_client.py` — dependency-free, fail-closed contract validator.
- `replay.py` — bounded, TTL-aware single-use request cache.
- `ed25519_verifier.py` — Ed25519 signature adapter (`cryptography>=41`).
- `tests/` — 26 tests covering every denial invariant, replay protection and
  the transform verdicts.

Run: `cd gate-client && python3 -m unittest discover -s tests`
