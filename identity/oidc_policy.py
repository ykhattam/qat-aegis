"""OIDC / JIT lifetime policy for the Qat-Aegis identity gate.

Rules enforced for CI: OIDC tokens <=15 min, JIT privileged access <=30 min.
"""

from __future__ import annotations

from collections.abc import Mapping

from findings import Finding

MAX_OIDC_MINUTES = 15
MAX_JIT_MINUTES = 30


def _lookup(config: Mapping, *keys: str):
    current = config
    for key in keys:
        if not isinstance(current, Mapping) or key not in current:
            return None
        current = current[key]
    return current


def check_oidc_config(config: Mapping) -> list[Finding]:
    findings: list[Finding] = []
    checks = (
        ("oidc_token_lifetime_minutes", ("oidc", "token_lifetime_minutes"), MAX_OIDC_MINUTES),
        ("jit_max_ttl_minutes", ("jit", "max_ttl_minutes"), MAX_JIT_MINUTES),
    )
    for label, keys, limit in checks:
        value = _lookup(config, *keys)
        if value is None:
            value = _lookup(config, label)
        if value is None:
            findings.append(
                Finding("oidc-config", 0, "missing_lifetime_policy", "critical", f"{label} is not set")
            )
            continue
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            findings.append(
                Finding("oidc-config", 0, "invalid_lifetime_policy", "critical", f"{label} is not numeric")
            )
            continue
        if value <= 0 or value > limit:
            findings.append(
                Finding(
                    "oidc-config",
                    0,
                    "lifetime_exceeded",
                    "critical",
                    f"{label}={value} exceeds {limit} minutes",
                )
            )
    return findings
