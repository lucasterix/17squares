#!/bin/bash
# p2-s13-semi queue 2: growth levels delta_k = 0.01 ... 0.0275 (step 0.0025), G_k = 0.5 g_fit(delta_k + 0.0025),
# g_fit(d) = 0.0135 d + 0.15 d^2 (FLOAT fit of the scout's NLP table); then both checkers per level.
cd "$(dirname "$0")"
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2 NUMBA_NUM_THREADS=2 VECLIB_MAXIMUM_THREADS=2
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
while kill -0 60443 2>/dev/null; do sleep 15; done
echo "queue2 start $(date)"
for L in "g0275 27/100000 11/400" "g0250 121/500000 1/40" "g0225 43/200000 9/400" "g0200 189/1000000 1/50" \
         "g0175 33/200000 7/400" "g0150 141/1000000 3/200" "g0125 59/500000 1/80" "g0100 12/125000 1/100"; do
  set -- $L
  /usr/bin/time $PY bbg.py $1 $2 $3 20000 > ../logs/bbg_$1.log 2>&1
  /usr/bin/time $PY checkA.py level ../data/$1 $2 $3 > ../logs/checkA_level_$1.log 2>&1; echo "checkA $1 exit $?" >> ../logs/exit_codes.txt
  /usr/bin/time $PY checkB.py level ../data/$1 $2 $3 > ../logs/checkB_level_$1.log 2>&1; echo "checkB $1 exit $?" >> ../logs/exit_codes.txt
  echo "level $1 done $(date)"
done
echo "queue2 done $(date)"
