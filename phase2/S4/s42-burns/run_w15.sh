#!/bin/bash
# stronger window w_rel = w_fr = 3/20 deg (same domains/handover as the 0.1 theorem); chain first, then pocket
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2 NUMBA_NUM_THREADS=2 VECLIB_MAXIMUM_THREADS=2
export S42_KAPPA_BB=26180/10000000 S42_KAPPA_FF=52360/10000000   # >= sin(0.15 deg) = 0.00261799..., sin(0.3 deg) = 0.00523596...
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S4/s42-burns/code
date
/usr/bin/time -p $PY bb.py chain ../cert_w15/chain.jsonl --w 3/20 > ../runs/w15_chain.log 2>&1
date
/usr/bin/time -p $PY bb.py pocket ../cert_w15/pocket.jsonl --w 3/20 > ../runs/w15_pocket.log 2>&1
date
echo DONE
