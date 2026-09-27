#!/bin/bash
# p2-s13-semi queue D05G (restart attempt 2): waits for the sentinel "queue4b done" in ../logs/queue4b.log, then runs ONE
# growth level on the radius-1/20 domain (profile D05, informational): delta_k = 3/100, G = 27/100000, i.e. "no solution
# of any node system with 3/100 <= |z|_inf <= 1/20 and d <= 27/100000" -- the node side of g_cert = 2.7e-4 on (0.03, rho]
# for any future rho <= 1/20. Checkers A, B, C only if the producer finishes with an empty stack.
cd "$(dirname "$0")"
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2 NUMBA_NUM_THREADS=2 VECLIB_MAXIMUM_THREADS=2
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
NODE=/opt/homebrew/bin/node
EX=../logs/exit_codes_final.txt
until grep -q "queue4b done" ../logs/queue4b.log 2>/dev/null; do sleep 20; done
echo "queueD05G start $(date)"
/usr/bin/time $PY bbg05.py g05_030 27/100000 3/100 3000 > ../logs/bbg05_g05_030.log 2>&1
if grep -q "stack=0 " ../logs/bbg05_g05_030.log && ! grep -q ABORT ../logs/bbg05_g05_030.log; then
  /usr/bin/time $PY checkA.py level ../data/g05_030 27/100000 3/100 --profile D05 > ../logs/checkA_level_g05_030.log 2>&1; echo "checkA g05_030 exit $?" >> $EX
  /usr/bin/time $PY checkB.py level ../data/g05_030 27/100000 3/100 --profile D05 > ../logs/checkB_level_g05_030.log 2>&1; echo "checkB g05_030 exit $?" >> $EX
  /usr/bin/time $NODE checkC.mjs level ../data/g05_030 27/100000 3/100 --profile D05 > ../logs/checkC_level_g05_030.log 2>&1; echo "checkC g05_030 exit $?" >> $EX
fi
echo "queueD05G done $(date)"
