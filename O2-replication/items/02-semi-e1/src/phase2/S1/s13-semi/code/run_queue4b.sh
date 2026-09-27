#!/bin/bash
# p2-s13-semi queue 4b (restart attempt 2; replaces queue3b and queue4): waits for the sentinel "queue2 done" in
# ../logs/queue2.log (never on foreign PIDs), then
#  (1) final re-verification with the final checker code: main0 leaves and central_main0 (A, B, C);
#  (2) checker C (Node.js) on every growth level;
#  (3) negative controls: negctl producer (probe boxes clipped), tamper.py (TA-TJ, TD), run_negchecks_final.sh (A, B, C);
#  (4) node side at D = 1/20 (profile D05, informational): resume bb05 main05, checkers A, B, C, D05-as-D03 tamper.
cd "$(dirname "$0")"
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2 NUMBA_NUM_THREADS=2 VECLIB_MAXIMUM_THREADS=2
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
NODE=/opt/homebrew/bin/node
EX=../logs/exit_codes_final.txt
until grep -q "queue2 done" ../logs/queue2.log 2>/dev/null; do sleep 20; done
echo "queue4b start $(date)"
/usr/bin/time $PY checkA.py leaves ../data/main0 0 > ../logs/final_checkA_leaves_main0.log 2>&1; echo "checkA main0 exit $?" >> $EX
/usr/bin/time $PY checkB.py leaves ../data/main0 0 > ../logs/final_checkB_leaves_main0.log 2>&1; echo "checkB main0 exit $?" >> $EX
/usr/bin/time $NODE checkC.mjs leaves ../data/main0 0 > ../logs/final_checkC_leaves_main0.log 2>&1; echo "checkC main0 exit $?" >> $EX
/usr/bin/time $PY checkA.py central ../cert/central_main0 0 1/100 > ../logs/final_checkA_central_main0.log 2>&1; echo "checkA central_main0 exit $?" >> $EX
/usr/bin/time $PY checkB.py central ../cert/central_main0 0 1/100 > ../logs/final_checkB_central_main0.log 2>&1; echo "checkB central_main0 exit $?" >> $EX
/usr/bin/time $NODE checkC.mjs central ../cert/central_main0 0 1/100 > ../logs/final_checkC_central_main0.log 2>&1; echo "checkC central_main0 exit $?" >> $EX
$NODE checkC.mjs inventory > ../logs/final_checkC_inventory.log 2>&1; echo "checkC inventory exit $?" >> $EX
echo "final main0/central done $(date)"
for L in "g030 27/100000 3/100" "g0275 27/100000 11/400" "g0250 121/500000 1/40" "g0225 43/200000 9/400" \
         "g0200 189/1000000 1/50" "g0175 33/200000 7/400" "g0150 141/1000000 3/200" "g0125 59/500000 1/80" \
         "g0100 12/125000 1/100"; do
  set -- $L
  /usr/bin/time $NODE checkC.mjs level ../data/$1 $2 $3 > ../logs/checkC_level_$1.log 2>&1; echo "checkC $1 exit $?" >> $EX
done
echo "checkC levels done $(date)"
/usr/bin/time $PY negctl.py > ../logs/negctl_producer_final.log 2>&1
/usr/bin/time $PY tamper.py > ../logs/tamper_final.log 2>&1
bash run_negchecks_final.sh > ../logs/run_negchecks_final.log 2>&1
echo "negchecks final done $(date)"
/usr/bin/time $PY bb05.py main05 0 20000 >> ../logs/bb_main05.log 2>&1
/usr/bin/time $PY checkA.py leaves ../data/main05 0 --profile D05 > ../logs/checkA_leaves_main05.log 2>&1; echo "checkA main05 exit $?" >> $EX
/usr/bin/time $PY checkB.py leaves ../data/main05 0 --profile D05 > ../logs/checkB_leaves_main05.log 2>&1; echo "checkB main05 exit $?" >> $EX
/usr/bin/time $NODE checkC.mjs leaves ../data/main05 0 --profile D05 > ../logs/checkC_leaves_main05.log 2>&1; echo "checkC main05 exit $?" >> $EX
/usr/bin/time $NODE checkC.mjs central ../cert/central05_main05 0 1/100 --profile D05 > ../logs/checkC_central05.log 2>&1; echo "checkC central05 exit $?" >> $EX
for ck in checkA checkB checkC; do
  if [ "$ck" == "checkC" ]; then $NODE checkC.mjs leaves ../data/main05 0 > ../logs/negF_checkC_main05_as_D03.log 2>&1; ec=$?
  else $PY $ck.py leaves ../data/main05 0 > ../logs/negF_${ck}_main05_as_D03.log 2>&1; ec=$?; fi
  if [ "$ec" == "1" ]; then st=PASS; else st=FAIL; fi
  echo "main05_as_D03 $ck expected=1 exit=$ec $st" >> ../logs/exit_codes_neg_final.txt
done
echo "queue4b done $(date)"
