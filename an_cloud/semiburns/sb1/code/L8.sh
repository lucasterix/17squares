#!/bin/bash
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/F2/sb1-chart/code
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMBA_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
SB1_SMALL=1 SB1_ALLG=1 nice -n 19 $PY profile.py L8 0.15 3 -5:2 pocket 10 >> ../runs/L8.log 2>&1
nice -n 19 $PY stress.py S3 0.15 3 -5 2 100 31 >> ../runs/S3.summary 2>&1
U=4.675530093604551
nice -n 19 $PY feas.py F3 $($PY -c "print($U+5e-4)") 0.15 3 -5 2 100 41 >> ../runs/F3.summary 2>&1
echo DONE >> ../runs/L8.log
