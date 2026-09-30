#!/bin/bash
# usage: run_prof.sh TAG rp ra betas [core] [nhop]
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMBA_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/F2/sb1-chart/code
nice -n 19 /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python profile.py "$@" >> ../runs/$1.log 2>&1
echo DONE >> ../runs/$1.log
