#!/usr/bin/env bash
# One-shot acceptance check for Qat-Aegis v1.0-PERSONAL.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

for d in gate-client/tests identity/tests audit/tests telemetry/tests redteam/tests runtime/tests adapters/tests; do
  echo "== $d"
  python3 -m unittest discover -s "$d"
done

echo "== rehearsal"
python3 scripts/rehearsal.py

echo "== activation"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
python3 scripts/activate.py --out "$TMP"

echo "== qat lab level 1"
python3 scripts/qat_lab_activate.py --out "$TMP/qat-lab"

echo "== CI gate"
python3 audit/ci_checks.py --root .

echo "FINAL CHECK: PASS — Qat-Aegis v1.0-PERSONAL"
