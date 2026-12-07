"""Static secret scanner for the Qat-Aegis identity CI gate.

Findings never contain the secret value itself, only a kind and length.
Placeholder values and lines explicitly marked `# pragma: allowlist secret`
are ignored.
"""

from __future__ import annotations

import math
import re
from collections import Counter
from pathlib import Path
from typing import Iterable

from findings import Finding

SECRET_PATTERNS = (
    ("aws_access_key_id", re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b"), "critical"),
    ("github_token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{36,}\b"), "critical"),
    (
        "private_key",
        re.compile(r"-----BEGIN (?:RSA |EC |DSA |OPENSSH |ENCRYPTED )?PRIVATE KEY-----"),
        "critical",
    ),
    ("slack_token", re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}\b"), "high"),
    (
        "jwt",
        re.compile(r"\beyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\b"),
        "high",
    ),
    (
        "secret_assignment",
        re.compile(
            r"(?i)\b(?:secret|password|passwd|api[_-]?key|access[_-]?token)"
            r"\s*[:=]\s*(?:[\"']([^\"']{12,})[\"']|([A-Za-z0-9+/=_-]{12,}+)(?!\s*\())"
        ),
        "critical",
    ),
)

ENTROPY_TOKEN = re.compile(r"[A-Za-z0-9+/=_-]{24,}")
ENTROPY_THRESHOLD = 4.2
PLACEHOLDER_WORDS = (
    "example",
    "placeholder",
    "dummy",
    "changeme",
    "sample",
    "fake",
    "redacted",
    "xxxx",
    "testtest",
)
ALLOWLIST_PRAGMA = "pragma: allowlist secret"
SKIP_DIRS = {".git", ".venv", "__pycache__", "target", "node_modules", "artifacts"}
SCAN_EXTENSIONS = {
    ".py", ".json", ".yaml", ".yml", ".toml", ".env", ".tf", ".tfvars",
    ".md", ".sh", ".txt", ".ini", ".cfg",
}


def shannon_entropy(value: str) -> float:
    counts = Counter(value)
    total = len(value)
    return -sum((n / total) * math.log2(n / total) for n in counts.values())


def _is_placeholder(value: str) -> bool:
    lowered = value.lower()
    if any(word in lowered for word in PLACEHOLDER_WORDS):
        return True
    if lowered.startswith("${") or lowered.startswith("<") or lowered.endswith(">"):
        return True
    return len(set(value)) == 1


def scan_text(text: str, path: str = "<text>") -> list[Finding]:
    findings: list[Finding] = []
    for line_no, line in enumerate(text.splitlines(), start=1):
        if ALLOWLIST_PRAGMA in line:
            continue
        for kind, pattern, severity in SECRET_PATTERNS:
            for match in pattern.finditer(line):
                matched = next((g for g in match.groups() if g), match.group(0))
                if _is_placeholder(matched):
                    continue
                findings.append(
                    Finding(
                        path=path,
                        line=line_no,
                        kind=kind,
                        severity=severity,
                        detail=f"redacted value, {len(match.group(0))} chars",
                    )
                )
        for match in ENTROPY_TOKEN.finditer(line):
            value = match.group(0)
            if "/" in value:  # paths are not secrets; avoids filename false positives
                continue
            if shannon_entropy(value) >= ENTROPY_THRESHOLD and not _is_placeholder(value):
                findings.append(
                    Finding(
                        path=path,
                        line=line_no,
                        kind="high_entropy_string",
                        severity="critical",
                        detail=f"redacted value, {len(value)} chars",
                    )
                )
    return findings


def scan_files(paths: Iterable[Path | str]) -> list[Finding]:
    findings: list[Finding] = []
    for raw in paths:
        path = Path(raw)
        if not path.is_file():
            continue
        data = path.read_bytes()
        if b"\x00" in data:
            continue
        findings.extend(scan_text(data.decode("utf-8", errors="ignore"), str(path)))
    return findings


def scan_tree(root: Path | str) -> list[Finding]:
    root_path = Path(root)
    files = [
        path
        for path in root_path.rglob("*")
        if path.is_file()
        and path.suffix.lower() in SCAN_EXTENSIONS
        and not (set(path.parts) & SKIP_DIRS)
    ]
    return scan_files(files)
