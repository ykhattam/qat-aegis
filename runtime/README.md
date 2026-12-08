# runtime — Personal Lab activation layer

`loop.py` processes an event stream end-to-end:

1. Edge PII redaction (`telemetry/redaction.py`).
2. Per-source rate limit and quarantine (`telemetry/overflow.py`).
3. Bermuth gate issuance with extension fields (dev key, in-process).
4. Qat gate verification with replay protection and three-valued verdicts.
5. **Simulated** Tier-1 action ledger, Tier-2 approvals queue, and denials.
6. Ed25519-signed evidence bundle for every decision.

No cloud API, host, egress rule or real secret is touched. Run:

```
python3 scripts/activate.py --out /mnt/data/tmp/opencode/qat-aegis-run
python3 -m unittest discover -s runtime/tests
```

Outputs: `ledger.jsonl`, `approvals.jsonl`, `denials.jsonl`,
`quarantine.jsonl`, `evidence.json`, `summary.json`.
