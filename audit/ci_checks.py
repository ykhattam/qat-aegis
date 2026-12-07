"""Qat-Aegis CI gate: static secrets, OIDC lifetimes and merge blocking."""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Mapping, Sequence
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "identity"))

from findings import Finding, SEVERITY_SCORE, format_findings  # noqa: E402
from oidc_policy import check_oidc_config  # noqa: E402
from scanner import scan_files, scan_tree  # noqa: E402


def should_block(findings: Sequence[Finding]) -> bool:
    """Block merge on any S >= 5 finding, per the Agent 6 charter."""
    return any(SEVERITY_SCORE.get(f.severity, 0) >= 5 for f in findings)


def check_paths(
    paths: Sequence[Path | str] = (),
    root: Path | str | None = None,
    oidc_config: Mapping | None = None,
) -> list[Finding]:
    findings: list[Finding] = []
    if paths:
        findings.extend(scan_files(paths))
    if root is not None:
        findings.extend(scan_tree(root))
    if oidc_config is not None:
        findings.extend(check_oidc_config(oidc_config))
    return findings


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Qat-Aegis CI identity gate")
    parser.add_argument("paths", nargs="*", help="files to scan")
    parser.add_argument("--root", help="scan a whole tree")
    parser.add_argument("--oidc-config", help="JSON config with lifetime values")
    args = parser.parse_args(argv)

    config = None
    if args.oidc_config:
        config = json.loads(Path(args.oidc_config).read_text())

    findings = check_paths(args.paths, args.root, config)
    print(format_findings(findings))
    verdict = "BLOCK" if should_block(findings) else "PASS"
    print(f"VERDICT: {verdict}")
    return 1 if verdict == "BLOCK" else 0


if __name__ == "__main__":
    raise SystemExit(main())
