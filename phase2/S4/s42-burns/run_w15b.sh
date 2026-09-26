#!/bin/bash
# after run_w15.sh: pocket slab 22 = [50.5, 50.75] deg at w = 3/20 (handover for the 0.15 theorem moved to 50.75 deg)
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S4/s42-burns
while ! grep -q DONE runs/run_w15.log; do sleep 60; done
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2 NUMBA_NUM_THREADS=2 VECLIB_MAXIMUM_THREADS=2
export S42_KAPPA_BB=26180/10000000 S42_KAPPA_FF=52360/10000000
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
cd code
date
/usr/bin/time -p $PY bb.py pocket ../cert_w15/pocket.jsonl 22 23 --w 3/20 > ../runs/w15_pocket22.log 2>&1
date
echo DONE
