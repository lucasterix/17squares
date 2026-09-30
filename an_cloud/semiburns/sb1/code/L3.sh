#!/bin/bash
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMBA_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 SB1_SMALL=1
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/F2/sb1-chart/code
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
run(){ nice -n 19 $PY profile.py L3 $1 $2 $3 pocket 10 >> ../runs/L3.log 2>&1; }
run 0.3 2 -6:3; run 0.5 2 -6:3; run 0.2 4 -6:3; run 0.2 6 -6:3; run 0.3 4 -6:3
run 0.1 1 -8.5:3; run 0.1 1 -9:3; run 0.1 1 -9.25:3; run 0.1 1 -9.5:3; run 0.1 0.5 -10:3
run 0.05 1 -9.5:3; run 0.065 1 -9.5:3; run 0.075 1 -9.5:3
run 0.1 2 -6:6; run 0.1 2 -6:9
echo DONE >> ../runs/L3.log
