#!/bin/bash
# p2-s13-semi queue HI (restart attempt 3, 27 Sep 04:00): ONE extra growth level on the D03 domain,
# delta_k = 11/400, G = 3/10000 (= 0.62 g_fit(11/400), 0.556 g_fit(3/100), 0.5545 g_float(3/100)), so that
# g_cert >= 3e-4 (the G1 gate number) on [11/400, 3/100]. Producer bbg.py (untrusted), then checkers A, B, C
# (final code, default profile D03) only if the producer finishes with an empty stack and no ABORT.
cd "$(dirname "$0")"
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2 NUMBA_NUM_THREADS=2 VECLIB_MAXIMUM_THREADS=2
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
NODE=/opt/homebrew/bin/node
EX=../logs/exit_codes_final.txt
echo "queueHI start $(date)"
R=g0275h; G=3/10000; DK=11/400
/usr/bin/time $PY bbg.py $R $G $DK 20000 > ../logs/bbg_$R.log 2>&1
if grep -q "stack=0 " ../logs/bbg_$R.log && ! grep -q ABORT ../logs/bbg_$R.log; then
  /usr/bin/time $PY checkA.py level ../data/$R $G $DK > ../logs/checkA_level_$R.log 2>&1; echo "checkA $R exit $?" >> $EX
  /usr/bin/time $PY checkB.py level ../data/$R $G $DK > ../logs/checkB_level_$R.log 2>&1; echo "checkB $R exit $?" >> $EX
  /usr/bin/time $NODE checkC.mjs level ../data/$R $G $DK > ../logs/checkC_level_$R.log 2>&1; echo "checkC $R exit $?" >> $EX
fi
echo "queueHI done $(date)"
