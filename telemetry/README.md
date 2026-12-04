# telemetry — Agent 3 (not started)

Vector TOML for edge PII stripping, per-source rate limits and overflow
quarantine buffers; OpenTelemetry Collector and Tetragon/Falco eBPF rules;
SPIFFE-signed workload batches and PQC-friendly batch sizing.

Exit criteria: <1% telemetry drop under Agent 5 flood test and 100% batch
signature verification. No noisy container may starve global ingestion.
