# Qat-Aegis Personal Lab Mode (no hardware purchase)

Status: acceptable for personal use, **not** Gate-0 compliant.

This mode exists for the phase where there is no budget for three hardware
FIDO2 keys and no intention to sell the project. It keeps the useful local
tooling and states the custody downgrade explicitly.

## What is usable today

- `python3 scripts/rehearsal.py` — 9/9 local end-to-end checks (dev keys).
- `python3 scripts/activate.py --out /mnt/data/tmp/opencode/qat-aegis-run` —
  processes a real event stream through redaction, quarantine, gate, simulated
  action ledger and signed evidence. All actions are simulated.
- `python3 audit/ci_checks.py --root .` — secret/OIDC CI gate.
- `python3 audit/evidence.py sign ... / verify ...` — signed decision bundles.
- Bermuth issuer + Qat gate client, including extension fields and verdicts.
- Telemetry redaction/quarantine, flood simulation, Python/CI checks.
- The local `qwen2.5-coder-1.5b` model for advisory triage only.

These need no cloud account, no hardware token and no internet spend.

## Explicit deviations from the v4.x spec

| Invariant | Personal Lab Mode | Consequence |
| --- | --- | --- |
| 2-of-3 hardware FIDO2 passkeys | Use **platform authenticators already owned** (WebAuthn/TPM/Secure Enclave on laptop or phone) or TOTP for Tier-2 approval | Device-bound, not portable hardware custody; **Gate 0 FAIL** |
| Physical root-of-trust custody | No secondary cloud account, no gatekeeper VM, no Tailscale binding | No production control plane exists; local-only |
| Out-of-band WORM + PQC archive | Not deployed | No forensic-tamper evidence; do not claim `Soter-PQC` compliance |
| Tier-1 live autonomy | Not enabled | Everything runs in rehearsal / advisory mode |
| 30-day shadow bake | Not started | No operational recall/FP measurements |

Never describe this mode as "production Qat-Aegis" or "CGSA compliant".
Call it **Qat-Aegis Personal Lab Mode**.

## Rules while in this mode

1. No cloud account, no `tofu apply`, no production keys, no real secrets in
   fixtures. Dev signing keys stay in a `0600` file and are disposable.
2. Tier-2 approvals use an owned platform authenticator or TOTP; record the
   decision as a signed evidence bundle with `audit/evidence.py`.
3. Keep `EMIT_EXTENSIONS` off unless both local sides are updated together.
4. Re-run the rehearsal and CI gate before any change to the token contract.
5. When hardware keys become affordable, start the `GATE0_RUNBOOK.md` and
   revoke all dev keys.

## Personal value without selling

- Hardening the Qat Lab estate locally (secret scanning, OIDC TTL checks,
  evidence bundles for invoice decisions).
- A demo of Bermuth's client-side halt using the local gate pair.
- A portfolio/reference artifact with clear, honest deviation labels.

No `LICENSE` file exists yet. Personal use needs none; add one before sharing.
