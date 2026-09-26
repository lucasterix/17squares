#!/bin/bash
# a3 FLOAT break search batches (2 sequential queues)
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2 NUMBA_NUM_THREADS=2
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/A/a3-checker
if [ "$1" = "q1" ]; then
  nice -n 5 $PY breaksearch.py side 0.01 400 11 > logs/break_side_0.01.log 2>&1
  nice -n 5 $PY breaksearch.py side 0.017 300 12 > logs/break_side_0.017.log 2>&1
  nice -n 5 $PY breaksearch.py growth 0.008 300 13 0.006741 0.0005 > logs/break_growth_0.008.log 2>&1
  nice -n 5 $PY breaksearch.py growth 0.01 200 14 0.006 0.0005 > logs/break_growth_0.01.log 2>&1
else
  nice -n 5 $PY breaksearch.py row:strut:8:3:16:1 0.01 200 21 1e-4 > logs/break_S4.log 2>&1
  nice -n 5 $PY breaksearch.py row:strut:3:3:12:1 0.01 200 22 1e-4 > logs/break_S13.log 2>&1
  nice -n 5 $PY breaksearch.py row:shelfmid:6 0.01 200 23 1e-4 > logs/break_shelf.log 2>&1
fi
echo done $1 >> logs/break_done.txt
