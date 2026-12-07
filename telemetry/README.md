# telemetry — Agent 3 (Tranche C local code done)

Vector TOML for edge PII stripping, per-source rate limits and overflow
quarantine buffers; OpenTelemetry Collector and Tetragon/Falco eBPF rules;
SPIFFE-signed workload batches and PQC-friendly batch sizing.

Exit criteria: <1% telemetry drop under Agent 5 flood test and 100% batch
signature verification. No noisy container may starve global ingestion.

## Implemented (local, no cloud)

- `redaction.py` — pattern and field-name PII redaction, with Luhn check for
  card numbers; raw values never emitted.
- `overflow.py` — token-bucket per source plus bounded quarantine queues.
  A full queue discards its oldest event; other sources are unaffected.
- `vector.toml.example` — Vector template using `throttle` with
  `key_field = "{{ source_ip }}"` and a disk sink buffer. TOML syntax checked
  with `tomllib`; **Vector runtime validation not performed**. Vector's
  throttle discards excess events — the Python quarantine layer retains them.
- `tests/` — 12 tests. Run: `python3 -m unittest discover -s telemetry/tests`

Still to build: SPIFFE batch signing, eBPF rules and OTel Collector wiring.
