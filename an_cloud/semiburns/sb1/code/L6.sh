#!/bin/bash
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/F2/sb1-chart/code
while ! grep -q DONE ../runs/L5.log 2>/dev/null; do sleep 20; done
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMBA_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 SB1_SMALL=1 SB1_ALLG=1
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
for rp in 0.52 0.55 0.57; do nice -n 19 $PY profile.py L6 $rp 2 -6:3 pocket 6 >> ../runs/L6.log 2>&1; done
unset SB1_ALLG
nice -n 19 $PY stress.py S1 0.15 2 -6 3 150 11 >> ../runs/S1.summary 2>&1
nice -n 19 $PY stress.py S1 0.3 2 -6 3 100 12 >> ../runs/S1.summary 2>&1
echo DONE >> ../runs/L6.log
