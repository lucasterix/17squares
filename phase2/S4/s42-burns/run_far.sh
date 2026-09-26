#!/bin/bash
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2 NUMBA_NUM_THREADS=2 VECLIB_MAXIMUM_THREADS=2
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S4/s42-burns/code
date
/usr/bin/time -p $PY bb.py pocketfar ../cert/pocketfar.jsonl > ../runs/bb_pocketfar.log 2>&1
date
/usr/bin/time -p $PY bb.py chainfar ../cert/chainfar.jsonl > ../runs/bb_chainfar.log 2>&1
date
echo DONE
