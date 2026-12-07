"""Shared finding type for the Qat-Aegis identity and audit gates."""

from __future__ import annotations

from dataclasses import dataclass

SEVERITY_SCORE = {
    "info": 1,
    "low": 2,
    "medium": 3,
    "high": 4,
    "critical": 5,
}


@dataclass(frozen=True)
class Finding:
    path: str
    line: int
    kind: str
    severity: str
    detail: str

    def __str__(self) -> str:
        return f"{self.severity}: {self.kind} at {self.path}:{self.line} ({self.detail})"


def format_findings(findings: list[Finding]) -> str:
    if not findings:
        return "no findings"
    return "\n".join(str(finding) for finding in findings)
