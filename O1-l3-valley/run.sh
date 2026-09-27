#!/usr/bin/env bash
# RUN / STATUS wrapper around code/o1run.py with the package venv.
#   bash run.sh start [-j N]        production run over cells/valley_203.txt (resumable: just start again)
#   bash run.sh status              progress, CPU used, ETA
# env: PY (default ./venv/bin/python), WORK (default ./work)
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PY="${PY:-$ROOT/venv/bin/python}"
WORK="${WORK:-$ROOT/work}"
cmd="${1:-status}"; shift || true
exec "$PY" -B "$ROOT/code/o1run.py" "$cmd" --work "$WORK" "$@"
