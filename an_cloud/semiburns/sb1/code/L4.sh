#!/bin/bash
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMBA_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 SB1_SMALL=1 SB1_ALLG=1
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/F2/sb1-chart/code
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
run(){ nice -n 19 $PY profile.py L4 $1 $2 $3 pocket 10 >> ../runs/L4.log 2>&1; }
run 0.3 2 -6:3; run 0.4 2 -6:3; run 0.5 2 -6:3; run 0.6 2 -6:3; run 0.3 3 -6:6
echo DONE >> ../runs/L4.log
