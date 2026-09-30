#!/bin/bash
# waits for L4, then runs frame-radius / relative-spread tests
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/F2/sb1-chart/code
while ! grep -q DONE ../runs/L4.log 2>/dev/null; do sleep 20; done
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMBA_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 SB1_SMALL=1
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
run(){ nice -n 19 $PY profile.py L5 $1 $2 $3 pocket 10 >> ../runs/L5.log 2>&1; echo "^ $1 $2 $3 RAF=$SB1_RAF" >> ../runs/L5.summary; }
SB1_RAF=5 run 0.15 2 -6:3
SB1_RAF=10 run 0.15 2 -6:3
SB1_RAF=20 run 0.15 2 -6:3
unset SB1_RAF
run 0.15 6 -2:2; run 0.15 8 -2:2; run 0.15 4 -4:3
echo DONE >> ../runs/L5.log
