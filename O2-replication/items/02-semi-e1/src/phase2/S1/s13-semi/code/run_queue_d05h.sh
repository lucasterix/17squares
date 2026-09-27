#!/bin/bash
# p2-s13-semi (restart attempt 3, 27 Sep 05:40): ONE extra growth level on the radius-1/20 domain (profile D05),
# delta_k = 3/100, G = 3/10000: "no node-system solution with 3/100 <= |z|_inf <= 1/20 and d <= 3/10000", so that the
# extension (Theorem x) has g_cert = 3e-4 on (3/100, 17/500] as well. Checkers A, B, C (--profile D05) only if the
# producer finishes with an empty stack and no ABORT.
cd "$(dirname "$0")"
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2 NUMBA_NUM_THREADS=2 VECLIB_MAXIMUM_THREADS=2
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
NODE=/opt/homebrew/bin/node
EX=../logs/exit_codes_final.txt
echo "queueD05H start $(date)"
R=g05_030h; G=3/10000; DK=3/100
/usr/bin/time $PY bbg05.py $R $G $DK 4000 > ../logs/bbg05_$R.log 2>&1
if grep -q "stack=0 " ../logs/bbg05_$R.log && ! grep -q ABORT ../logs/bbg05_$R.log; then
  /usr/bin/time $PY checkA.py level ../data/$R $G $DK --profile D05 > ../logs/checkA_level_$R.log 2>&1; echo "checkA $R exit $?" >> $EX
  /usr/bin/time $PY checkB.py level ../data/$R $G $DK --profile D05 > ../logs/checkB_level_$R.log 2>&1; echo "checkB $R exit $?" >> $EX
  /usr/bin/time $NODE checkC.mjs level ../data/$R $G $DK --profile D05 > ../logs/checkC_level_$R.log 2>&1; echo "checkC $R exit $?" >> $EX
fi
echo "queueD05H done $(date)"
