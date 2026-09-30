#!/bin/bash
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/F2/sb1-chart/code
while ! grep -q DONE ../runs/L6.log 2>/dev/null; do sleep 20; done
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMBA_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
export SB1_RAF=10
nice -n 19 $PY stress.py S2 0.15 2 -6 3 100 21 >> ../runs/S2.summary 2>&1
echo "^ RAF=$SB1_RAF (exported)" >> ../runs/S2.summary
unset SB1_RAF
echo DONE >> ../runs/L7.log
