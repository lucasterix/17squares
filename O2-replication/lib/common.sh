# shellcheck shell=bash
# Common settings of the O2 replication package (sourced by verify_all.sh, setup.sh, build.sh, run.sh).
#
# Overridable environment variables:
#   REPL_WORK   work directory (default: <package>/work)
#   WS          workspace mirror (default: $REPL_WORK/ws); must not contain spaces
#   REPL_OUT    result directory (default: <package>/results)
#   REPL_VENV   Python venv (default: <package>/venv)
#   PY          Python interpreter of the venv (default: $REPL_VENV/bin/python)
#   NODE        node binary (default: `command -v node`)
#   CXX         C++ compiler (default: clang++ if present, else g++)
#   CARGO       cargo binary (default: `command -v cargo`)

REPL_PKG="${REPL_PKG:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"
REPL_WORK="${REPL_WORK:-$REPL_PKG/work}"
WS="${WS:-$REPL_WORK/ws}"
REPL_OUT="${REPL_OUT:-$REPL_PKG/results}"
REPL_VENV="${REPL_VENV:-$REPL_PKG/venv}"
PY="${PY:-$REPL_VENV/bin/python}"
# system python (stdlib only) for the runner/relocation helpers
PY_SYS="${PY_SYS:-$(command -v python3 || echo "$PY")}"
NODE="${NODE:-$(command -v node || true)}"
CARGO="${CARGO:-$(command -v cargo || true)}"
if [ -z "${CXX:-}" ]; then
  if command -v clang++ >/dev/null 2>&1; then CXX=clang++; else CXX=g++; fi
fi
# the original workspace root on the Mac; relocate.py rewrites it to $WS in the copied sources
ORIG_ROOT=/Users/lucas/Documents/ChatGPT/maths/17squares-solo
# numba JIT caches (items 09, 10) go to the work tree, never next to the sources
NUMBA_CACHE_DIR="${NUMBA_CACHE_DIR:-$REPL_WORK/numba_cache}"
export REPL_PKG REPL_WORK WS REPL_OUT REPL_VENV PY PY_SYS NODE CARGO CXX ORIG_ROOT NUMBA_CACHE_DIR
