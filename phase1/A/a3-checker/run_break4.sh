#!/bin/bash
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2 NUMBA_NUM_THREADS=2
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/A/a3-checker
: > logs/break4.log
for rho in 0.005 0.008; do
 for v in "x2 1" "t2 1" "t2 -1" "y2 1" "t4 1" "t4 -1" "t13 1" "t13 -1" "x9 1" "x9 -1" "y9 1"; do nice -n 5 $PY breaksearch2.py extreme $rho 30 5 1e-4 $v >> logs/break4.log 2>&1; done
done
echo ALLDONE >> logs/break4.log
