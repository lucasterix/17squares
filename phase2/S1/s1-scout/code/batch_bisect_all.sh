#!/bin/zsh
# p2-s1-scout restart-2: all-class fibre-bootstrap radii with actual arb Hessian bounds x 1.05 (5% reserve). Sequential.
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2 NUMBA_NUM_THREADS=2 VECLIB_MAXIMUM_THREADS=2
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
$PY bisect_all.py none 0.01 0.017 2 1.05
$PY bisect_all.py "P13(t0,t3,t8,t7)" 0.05 0.15 4 1.05
$PY bisect_all.py "P12(mean038,t7,t0)" 0.05 0.1 3 1.05
$PY bisect_all.py "P0a(mean038,t7)" 0.03 0.06 3 1.05
$PY bisect_all.py "P14(t0,t8,t7)" 0.04 0.08 3 1.05
echo BATCH_DONE
