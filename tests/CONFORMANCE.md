# Conformance map — invariant to executable test

This is the Qat-Aegis conformance checklist, modelled on AGT's spec/test
discipline. A claim is only accepted when a test name below exists and passes.

| Invariant / claim | Test | Suite |
| --- | --- | --- |
| Signature required | `test_denies_bad_signature`, `test_denies_unsigned_token` | gate-client |
| No unsigned extra fields | `test_denies_unsigned_extra_field` | gate-client |
| `target != "*"` | `test_denies_wildcard_target` | gate-client |
| `count <= 1` | `test_denies_count_out_of_bounds` | gate-client |
| Dual-source criticality agreement | `test_denies_criticality_mismatch`, `test_denies_missing_dual_tag` | gate-client |
| Live, finite TTL | `test_denies_expired_ttl`, `test_denies_nan_expiry`, `test_denies_infinite_expiry` | gate-client |
| Tier-2 human approval | `test_denies_tier2_without_human_approval`, `test_allows_tier2_with_human_approval` | gate-client |
| Single-use token | `test_replayed_request_id_is_denied` | gate-client |
| Three-valued verdict | `test_tier2_denial_returns_require_approval_verdict`, `test_allow_verdict_is_allow` | gate-client |
| Replay cache TTL and bounds | `test_expired_key_can_be_reused`, `test_bounded_entries_evict_oldest` | gate-client |
| Secret purge / no high-entropy strings | `test_catches_aws_access_key`, `test_catches_high_entropy_string` | identity |
| OIDC <=15 min / JIT <=30 min | `test_denies_oidc_over_15_minutes`, `test_denies_jit_over_30_minutes` | identity |
| Merge block on S>=5 | `test_critical_blocks`, `test_high_does_not_block` | audit |
| Evidence verifiable / tamper-evident | `test_roundtrip_with_embedded_key`, `test_tampered_document_is_rejected` | audit |
| PII redaction | `test_email`, `test_ssn`, `test_phone`, `test_luhn_valid_card_is_redacted` | telemetry |
| Noisy source cannot starve others | `test_noisy_source_does_not_starve_others` | telemetry |
| Global drop <1% under flood | `test_global_drop_under_one_percent` | redteam |

Run all suites from the repo root:

```
for d in gate-client/tests identity/tests audit/tests telemetry/tests redteam/tests; do
  python3 -m unittest discover -s "$d" || exit 1
done
python3 audit/ci_checks.py --root .
```

Local end-to-end rehearsal: `python3 scripts/rehearsal.py` — 9/9 checks passed
on 2026-12-08 (dev keys, fixed clock). This is a dry run, not deployment proof.

Open conformance gaps: WORM test-delete rejection, PQC MTU check, eBPF smoke
test, Vector runtime validation, kill-switch drill, canary FP/recall data.
