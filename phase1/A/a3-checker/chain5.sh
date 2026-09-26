#!/bin/bash
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/A/a3-checker
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2
for i in $(seq 1 400); do grep -q ALLDONE logs/break4.log 2>/dev/null && break; sleep 3; done
nice -n 5 /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python breaksearch2.py sep 0.017 8 41 1e-4 > logs/break5_sep.log 2>&1
echo ALLDONE >> logs/break5_sep.log
