#!/usr/bin/env bash
# O2-replication: set up the Python venv (pinned versions from the original phase1/venv) and report the toolchain.
# Usage: bash setup.sh            (creates ./venv; PYTHON=python3.14 bash setup.sh to choose the interpreter)
set -euo pipefail
cd "$(dirname "$0")"
source lib/common.sh

PYTHON="${PYTHON:-}"
if [ -z "$PYTHON" ]; then
  for c in python3.14 python3.13 python3.12 python3; do
    if command -v "$c" >/dev/null 2>&1; then PYTHON=$(command -v "$c"); break; fi
  done
fi
[ -n "$PYTHON" ] || { echo "setup: no python3 found" >&2; exit 1; }
echo "setup: base interpreter $PYTHON ($("$PYTHON" --version 2>&1))"
case "$("$PYTHON" -c 'import sys; print("%d.%d" % sys.version_info[:2])')" in
  3.14) ;;
  *) echo "setup: NOTE: the original runs used Python 3.14.6; this is $("$PYTHON" --version 2>&1)." \
          "If a pinned wheel is missing for this version, install Python 3.14 (see README)." ;;
esac

if [ ! -x "$REPL_VENV/bin/python" ]; then
  "$PYTHON" -m venv "$REPL_VENV"
fi
"$REPL_VENV/bin/python" -m pip install --upgrade pip >/dev/null
"$REPL_VENV/bin/python" -m pip install -r requirements.txt
"$REPL_VENV/bin/python" - <<'EOF'
import importlib.metadata as md, sys
print("venv python", sys.version.split()[0])
for p in ["python-flint", "mpmath", "numpy", "sympy", "gmpy2", "scipy", "numba", "llvmlite", "highspy"]:
    try:
        print("  %-13s %s" % (p, md.version(p)))
    except md.PackageNotFoundError:
        print("  %-13s MISSING" % p)
import flint, mpmath, numpy, sympy, gmpy2  # noqa: F401  (import test)
print("imports ok")
EOF

echo
echo "toolchain:"
if [ -n "$NODE" ]; then echo "  node   $($NODE --version)"; else echo "  node   MISSING (needed by items 01, 02 and others; install Node.js >= 20)"; fi
if [ -n "$CARGO" ]; then echo "  cargo  $($CARGO --version)"; echo "  rustc  $(rustc --version 2>/dev/null || echo '?')"; else echo "  cargo  MISSING (needed by item 01, Rust checker S3.3; see RUST_TOOLCHAIN.md)"; fi
echo "  CXX    $CXX: $($CXX --version 2>/dev/null | head -1)"
for t in tar gzip unzip make; do
  if command -v $t >/dev/null 2>&1; then echo "  $t ok"; else echo "  $t MISSING"; fi
done
echo "setup done. Next: bash verify_all.sh --smoke   (then the full run, see README.md)"
