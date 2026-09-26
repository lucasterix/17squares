#!/bin/bash
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2 NUMBA_NUM_THREADS=2
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/A/a3-checker
: > logs/break3.log
for d in 0.0003 0.001 0.004 0.008 0.01; do for v in "t7 1" "t7 -1" "t0 1" "t8 1"; do nice -n 5 $PY breaksearch2.py growth3 $d 40 7 0.006741 $v >> logs/break3.log 2>&1; done; done
echo ALLDONE >> logs/break3.log
