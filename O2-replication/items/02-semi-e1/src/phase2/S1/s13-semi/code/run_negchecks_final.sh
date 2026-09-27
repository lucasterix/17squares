#!/bin/bash
# p2-s13-semi: FINAL negative-control run with the final checker code (restart attempt 2).
# Every control directory is checked by all three checkers (A: python-flint, B: pure Python, C: Node.js BigInt);
# expected exit code in column 2.
cd "$(dirname "$0")"
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
NODE=/opt/homebrew/bin/node
OUT=../logs/exit_codes_neg_final.txt
: > $OUT
run() {  # name expected mode dir DL
  for ck in checkA checkB checkC; do
    if [ "$ck" == "checkC" ]; then $NODE checkC.mjs $3 $4 $5 > ../logs/negF_${ck}_$1.log 2>&1; ec=$?
    else $PY $ck.py $3 $4 $5 > ../logs/negF_${ck}_$1.log 2>&1; ec=$?; fi
    if [ "$ec" == "$2" ]; then st=PASS; else st=FAIL; fi
    echo "$1 $ck expected=$2 exit=$ec $st" >> $OUT
  done
}
run main0_as_DL1e-3 1 leaves ../data/main0 1/1000
for T in TA TB TC TD TE TF TG TI TJ; do
  if [ "$T" == "TD" ]; then run $T 1 leaves ../data/neg/$T 1/1000; else run $T 1 leaves ../data/neg/$T 0; fi
done
for d in ../data/neg/probeX_*; do
  k=${d##*_}
  DLp=$($PY -c "import json;print(json.load(open('$d/shard_0000.json'))['leaves'][0]['DL'])")
  run probeX_$k 0 nodes $d $DLp
  DLf=$($PY -c "import json;print(json.load(open('../data/neg/forgeX_$k/shard_0000.json'))['leaves'][0]['DL'])")
  run forgeX_$k 1 nodes ../data/neg/forgeX_$k $DLf
done
run forgeE1 1 nodes ../data/neg/forgeE1 0
[ -d ../data/neg/D02_box30 ] && run D02_box30_as_D03 1 nodes ../data/neg/D02_box30 0
echo "negchecks final done $(date)" >> $OUT
cat $OUT
