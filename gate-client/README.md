# gate-client — adapter to Bermuth Zervan-Gate

Client-only boundary. No Rego, GBNF, JSON Schema or policy bundle is authored
here; the gate is owned by `platforms/bermuth-vector/gate/`.

Required behavior:

- Send `{action, target, criticality_cloud, criticality_identity, ttl, request_id}`.
- Accept a token only if the signature verifies, TTL is live, `target != "*"`,
  `count <= 1`, and both criticality sources agree.
- Fail closed on unsigned/malformed/expired tokens; route Tier-2 actions to
  FIDO2 human approval regardless of token.

Planned files (not yet implemented): `verify.py`, `client.py`, `tests/`.
