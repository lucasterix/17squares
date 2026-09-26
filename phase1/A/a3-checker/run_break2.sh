#!/bin/bash
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2 NUMBA_NUM_THREADS=2
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/A/a3-checker
: > logs/break2.log
for d in 0.001 0.004 0.008 0.01; do nice -n 5 $PY breaksearch2.py growth2 $d 150 $(echo "$d*100000" | bc | cut -d. -f1) 0.006741 >> logs/break2.log 2>&1; done
nice -n 5 $PY breaksearch2.py sep 0.017 6 31 1e-4 >> logs/break2.log 2>&1
echo ALLDONE >> logs/break2.log
