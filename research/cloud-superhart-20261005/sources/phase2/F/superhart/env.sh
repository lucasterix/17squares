#!/bin/bash
export S="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
if [[ "$S" == /root/* ]]; then
  export PY=/root/schranke/.venv/bin/python3
  export KLEDDAMAG_SRC=/root/schranke/kleddamag/bounds/4.66001/global_src
else
  export PY=/Users/lucas/s17/17squares/research/claude-global-20260928/steps/local/.venv/bin/python3
  export KLEDDAMAG_SRC=/Users/lucas/s17/kleddamag/bounds/4.66001/global_src
fi
export PYTHONPYCACHEPREFIX="$S/pycache" NUMBA_CACHE_DIR="$S/numba_cache" TMPDIR="$S/tmp"
export LP_SOLVER=simplex CHECK_SAFETY=1e-5 LP_TUNE=1 TB_WIDTHS=1/1500 THM_LIBS=0
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMBA_NUM_THREADS=1
export EARLY_OPEN=0 EARLY_MARGIN=0 NODE_STRIDES=16,4,1
