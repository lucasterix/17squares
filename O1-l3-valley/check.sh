#!/usr/bin/env bash
# CHECK after the run: merge the certificates, build the C++ checkers with g4b's exact flags (build.sh), run them
# (far checker --partial per cell as g4b's far family; local checker --partial on the raw level-3 roots; if all cells are
# closed: FULL mode over g4b's 4 697 + our 203 cells = all 4 900 cells of [10,80]^2), run the negative controls
# (g4b's nc_far2.py and nc_bf.py) and write <work>/results/ with RESULT.json and SHA256SUMS.
#   bash check.sh [-j N] [--full auto|yes|no] [--no-local]
# exit 0: every closed cell verified and all negative controls behave (OPEN cells are listed in RESULT.json);
# exit 1: a checker rejection or a misbehaving control.   env: PY (default ./venv/bin/python), WORK (default ./work)
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PY="${PY:-$ROOT/venv/bin/python}"
WORK="${WORK:-$ROOT/work}"
exec "$PY" -B "$ROOT/code/o1check.py" --work "$WORK" "$@"
