"""Fail-closed client for Bermuth's Zervan-Gate execution tokens.

This module is deliberately dependency-free and policy-free: it validates the
contract and signature only. All Rego, GBNF and JSON Schema authoring belongs
to Bermuth `gate/`.
"""

from __future__ import annotations

import json
import math
import time
from dataclasses import dataclass
from typing import Any, Callable, Mapping

from replay import ReplayCache

SignedVerifier = Callable[[bytes, str], bool]

DEFAULT_TIER2_ACTIONS = frozenset(
    {
        "host_isolation",
        "container_kill",
        "vm_kill",
        "db_severance",
        "network_severance",
    }
)

TOKEN_FIELDS = (
    "issuer",
    "action",
    "target",
    "count",
    "criticality_cloud",
    "criticality_identity",
    "ttl_expires_at",
    "request_id",
)


@dataclass(frozen=True)
class Decision:
    allowed: bool
    reason: str
    verdict: str = "deny"

    def __bool__(self) -> bool:
        return self.allowed


def _deny(reason: str) -> Decision:
    return Decision(False, reason)


ALLOW = Decision(True, "ok", "allow")
REQUIRE_APPROVAL = Decision(
    False, "tier-2 action requires FIDO2 human approval", "require_approval"
)


def canonical_payload(token: Mapping[str, Any]) -> bytes:
    """Deterministic bytes signed by the gate; excludes the signature field."""
    payload = {key: token[key] for key in TOKEN_FIELDS}
    return json.dumps(
        payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False
    ).encode("utf-8")


class GateClient:
    """Verifies an execution token before Qat-Aegis may execute anything.

    `verifier` receives the canonical payload bytes and the signature string.
    It must return True only for a genuine Bermuth signature; any exception is
    treated as a denial. `now` is injectable for deterministic testing.
    """

    def __init__(
        self,
        verifier: SignedVerifier,
        *,
        issuer: str = "bermuth-zervan-gate",
        tier2_actions: frozenset[str] = DEFAULT_TIER2_ACTIONS,
        now: Callable[[], float] = time.time,
        replay_cache: ReplayCache | None = None,
    ) -> None:
        self._verifier = verifier
        self._issuer = issuer
        self._tier2_actions = tier2_actions
        self._now = now
        self._replay_cache = replay_cache

    def accept(
        self, token: Mapping[str, Any], *, human_approved: bool = False
    ) -> Decision:
        if not isinstance(token, Mapping):
            return _deny("token is not a mapping")

        missing = [key for key in (*TOKEN_FIELDS, "signature") if key not in token]
        if missing:
            return _deny(f"missing field: {missing[0]}")
        unexpected = set(token) - {*TOKEN_FIELDS, "signature"}
        if unexpected:
            return _deny(f"unsigned extra field: {sorted(unexpected)[0]}")

        action = token["action"]
        target = token["target"]
        count = token["count"]
        if not isinstance(action, str) or not action.strip():
            return _deny("invalid action")
        if not isinstance(target, str) or not target.strip():
            return _deny("invalid target")
        if isinstance(count, bool) or not isinstance(count, int):
            return _deny("count must be an integer")

        try:
            canonical = canonical_payload(token)
        except (KeyError, TypeError, ValueError):
            return _deny("token cannot be canonicalised")

        signature = token["signature"]
        if not isinstance(signature, str) or not signature:
            return _deny("missing signature")
        try:
            if not self._verifier(canonical, signature):
                return _deny("invalid signature")
        except Exception:
            return _deny("verifier error")

        if token["issuer"] != self._issuer:
            return _deny("unexpected issuer")
        if target == "*":
            return _deny("wildcard target")
        if count < 1 or count > 1:
            return _deny("count out of bounds")
        if token["criticality_cloud"] != token["criticality_identity"]:
            return _deny("dual-source criticality mismatch")
        for field in ("criticality_cloud", "criticality_identity", "request_id"):
            value = token[field]
            if not isinstance(value, str) or not value.strip():
                return _deny(f"invalid {field}")

        expires = token["ttl_expires_at"]
        if isinstance(expires, bool) or not isinstance(expires, (int, float)):
            return _deny("invalid ttl_expires_at")
        if not math.isfinite(expires):
            return _deny("non-finite ttl_expires_at")
        current = self._now()
        if expires <= current:
            return _deny("expired token")

        if action in self._tier2_actions and not human_approved:
            return REQUIRE_APPROVAL

        if self._replay_cache is not None and not self._replay_cache.consume(
            token["request_id"], current
        ):
            return _deny("replayed request_id")

        return ALLOW
