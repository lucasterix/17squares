#!/bin/bash
# (revised 20:28) after run_w15.sh (pocket [45,50.5] at w=3/20): chain [50.625,58] in 1/8 slabs (59 x 32 roots).
# pocketx [50.5,50.625] is NOT run (estimated 3.5 h wall at the current machine load) -> gap (50.5,50.625) OPEN at w=0.15.
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S4/s42-burns
while ! grep -q DONE runs/run_w15.log; do sleep 30; done
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2 NUMBA_NUM_THREADS=2 VECLIB_MAXIMUM_THREADS=2
export S42_KAPPA_BB=26180/10000000 S42_KAPPA_FF=52360/10000000
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
cd code
date
S42_BRANGE_CHAIN=405/8,58 S42_SLAB=1/8 /usr/bin/time -p $PY bb.py chain ../cert_w15/chain8.jsonl --w 3/20 > ../runs/w15_chain8.log 2>&1
date
echo DONE
