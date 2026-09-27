#!/bin/bash
# p2-s13-semi (restart attempt 3): negative controls for level g0275h with checkers A, B, C (final code).
cd "$(dirname "$0")"
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2 NUMBA_NUM_THREADS=2 VECLIB_MAXIMUM_THREADS=2
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
NODE=/opt/homebrew/bin/node
OUT=../logs/exit_codes_neg_final.txt
echo "neg_hi start $(date)"
$PY tamper_hi.py > ../logs/tamper_hi.log 2>&1 || { echo "tamper_hi failed"; exit 2; }
run() {  # name expected dir DL delta_k
  for ck in checkA checkB checkC; do
    if [ "$ck" == "checkC" ]; then /usr/bin/time $NODE checkC.mjs level $3 $4 $5 > ../logs/negF_${ck}_$1.log 2>&1; ec=$?
    else /usr/bin/time $PY $ck.py level $3 $4 $5 > ../logs/negF_${ck}_$1.log 2>&1; ec=$?; fi
    if [ "$ec" == "$2" ]; then st=PASS; else st=FAIL; fi
    echo "$1 $ck expected=$2 exit=$ec $st" >> $OUT
  done
}
run g0275h_TD 1 ../data/neg/g0275h_TD 1/1000 11/400
run g0275h_TZ 1 ../data/neg/g0275h_TZ 3/10000 11/400
run g0275h_as_DL1e-3 1 ../data/g0275h 1/1000 11/400
echo "neg_hi done $(date)"
