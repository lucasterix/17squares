#!/bin/bash
# sequential multistart KKT sampling, one process at a time, threads=1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMBA_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g5-kkt-enum/src
for spec in "3 60" "4 150" "5 900" "6 900" "7 1100" "8 1100" "9 1200" "10 1500" "11 1800"; do
  set -- $spec
  $PY sample_small.py $1 1000 1000000 ../out/samp_n$1.jsonl $2 >> ../logs/sampling.log 2>&1
done
echo ALLDONE >> ../logs/sampling.log
