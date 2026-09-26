#!/bin/sh
# sequential queue (one heavy process at a time), nice 5, 1 thread
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMBA_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g10-local-tables/src
n=0
while pgrep -f "check_corner2|corner2_2d" > /dev/null; do sleep 10; n=$((n+1)); if [ $n -gt 90 ]; then break; fi; done
PARVER=2 nice -n 5 $PY scan.py E1,Burns,L3,M2,Cantrell,S007 1/1000,3/1000,1/100,2/100,3/100,5/100 0,1/1000,3/1000,1/100,2/100,3/100 ../logs/scan1_par2.jsonl 400 > ../logs/scan1_par2.log 2>&1
PARVER=2 nice -n 5 $PY scan.py E1,Burns,L3 1/20,1/10,3/20,1/5,1/4 0 ../logs/scan_rpos.jsonl 3000 > ../logs/scan_rpos.log 2>&1
echo done > ../logs/queue1.done
