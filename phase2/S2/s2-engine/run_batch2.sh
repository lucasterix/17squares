#!/bin/bash
# batch 2: n8 optimum fix + violated-restricted validation trees (sequential, one process at a time)
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S2/s2-engine
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2 NUMBA_NUM_THREADS=2 VECLIB_MAXIMUM_THREADS=2
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
V=$($PY -c "import sys; sys.path.insert(0,'.'); import cases; print(' '.join(cases.VIOL))")
/usr/bin/time -l $PY validate.py $V
/usr/bin/time -l $PY bigval.py n8fix
