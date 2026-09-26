#!/bin/bash
# after the degree survey: extra sampling at n=12,13 for the growth trend (one heavy process at a time)
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMBA_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g5-kkt-enum/src
until grep -q QUEUE2DONE ../logs/queue2.log 2>/dev/null; do sleep 20; done
for spec in "12 600" "13 600"; do
  set -- $spec
  $PY sample_small.py $1 1000 1000000 ../out/samp_n$1.jsonl $2 >> ../logs/sampling.log 2>&1
done
echo QUEUE3DONE >> ../logs/sampling.log
