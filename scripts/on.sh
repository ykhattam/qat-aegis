#!/usr/bin/env bash
# Local "on" switch for Qat-Aegis Personal Lab Mode.
# No cloud, hardware, FIDO keys or production secrets are touched.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
python3 scripts/rehearsal.py
python3 audit/ci_checks.py --root .
echo "PERSONAL LAB MODE: ON (local only; no cloud/hardware)"
