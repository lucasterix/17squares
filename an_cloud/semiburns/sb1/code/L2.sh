#!/bin/bash
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMBA_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 SB1_SMALL=1
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/F2/sb1-chart/code
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
for ra in 2 1 3; do for rp in 0.1 0.15 0.2 0.075; do
  nice -n 19 $PY profile.py L2 $rp $ra -6:3 pocket 10 >> ../runs/L2.log 2>&1
done; done
echo DONE >> ../runs/L2.log
