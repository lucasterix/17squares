#!/bin/bash
# additional control: main0 certificates with all leaf DL fields forged to 1/1000 (replay must fail)
cd "$(dirname "$0")"
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
OUT=../logs/exit_codes_neg.txt
for ck in checkA checkB; do
  $PY $ck.py leaves ../data/neg/TD 1/1000 > ../logs/neg_${ck}_TD.log 2>&1; ec=$?
  if [ "$ec" == "1" ]; then st=PASS; else st=FAIL; fi
  echo "TD_DLforged_1e-3 $ck expected=1 exit=$ec $st" >> $OUT
done
