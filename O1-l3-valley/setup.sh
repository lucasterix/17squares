#!/usr/bin/env bash
# SETUP: Python venv with the pinned packages (requirements.txt), build of the C++ checker (build.sh), version report.
# env: PYTHON (interpreter for the venv, default python3; >= 3.12 required: numpy==2.5.3 has no Python 3.11 wheels;
#      the pins come from a 3.14.6 venv; wheels exist for Linux x86_64/aarch64 with glibc >= 2.28 and macOS, py3.12-3.14),
#      VENV (default ./venv), CXX (C++17 compiler, default clang++ > g++ > c++).
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PYTHON="${PYTHON:-python3}"
VENV="${VENV:-$ROOT/venv}"
command -v "$PYTHON" >/dev/null 2>&1 || { echo "setup: $PYTHON not found (set PYTHON=/path/to/python3.12+)" >&2; exit 2; }
"$PYTHON" - <<'EOF' || { echo "setup: Python >= 3.12 required (numpy 2.5.3); set PYTHON=/path/to/python3.12+ (3.14 recommended)" >&2; exit 2; }
import sys
v = sys.version_info
print('setup: interpreter %s (%d.%d.%d)' % (sys.executable, v[0], v[1], v[2]))
sys.exit(0 if v >= (3, 12) else 1)
EOF
if [ ! -x "$VENV/bin/python" ]; then
  "$PYTHON" -m venv "$VENV" || { echo "setup: 'python -m venv' failed (Debian/Ubuntu: apt install python3-venv)" >&2; exit 2; }
fi
if ! "$VENV/bin/python" -m pip install --disable-pip-version-check -q -r "$ROOT/requirements.txt"; then
  echo "setup: pip could not install the pinned versions for this Python. Use Python 3.14 (the pins come from 3.14.6)," >&2
  echo "       e.g. 'uv python install 3.14' and PYTHON=\$(uv python find 3.14) bash setup.sh -- and report it." >&2
  exit 3
fi
bash "$ROOT/build.sh" far
echo "---------------------------------------------------------------- versions"
"$VENV/bin/python" - <<'EOF'
import sys, platform, importlib.metadata as md
print('python      ', sys.version.split()[0], sys.executable)
print('platform    ', platform.platform(), platform.machine())
for p in ('numpy', 'highspy', 'python-flint', 'mpmath'):
    print('%-12s' % p, md.version(p))
EOF
( cd "$ROOT/code/s42l3bf" && PYTHONDONTWRITEBYTECODE=1 G4B_W=1/10 "$VENV/bin/python" -c \
  "import geom, flp, rig, bb_s42_orig; print('engine import ok: W_DEG', geom.W_DEG, 'KAPPA_BB', geom.KAPPA_BB, 'target', bb_s42_orig.U_HI + bb_s42_orig.MU_P)" )
tail -n 1 "$ROOT/build/BUILD_INFO.txt"
echo "cores: $("$VENV/bin/python" -c 'import os; print(os.cpu_count())')"
echo "setup OK -> next: bash SMOKE_TEST.sh"
