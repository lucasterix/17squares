#!/bin/bash
# p2-s13-semi: run both checkers on every negative-control / tamper directory; expected exit codes in column 2.
cd "$(dirname "$0")"
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
OUT=../logs/exit_codes_neg.txt
: > $OUT
run() {  # name expected mode dir DL
  for ck in checkA checkB; do
    $PY $ck.py $3 $4 $5 > ../logs/neg_${ck}_$1.log 2>&1
    ec=$?
    if [ "$ec" == "$2" ]; then st=PASS; else st=FAIL; fi
    echo "$1 $ck expected=$2 exit=$ec $st" >> $OUT
  done
}
run main0_as_DL1e-3 1 leaves ../data/main0 1/1000
for T in TA TB TC TE TF TG TI TJ; do run $T 1 leaves ../data/neg/$T 0; done
for d in ../data/neg/probeX_*; do
  k=${d##*_}
  DLp=$($PY -c "import json;print(json.load(open('$d/shard_0000.json'))['leaves'][0]['DL'])")
  run probeX_$k 0 nodes $d $DLp
  DLf=$($PY -c "import json;print(json.load(open('../data/neg/forgeX_$k/shard_0000.json'))['leaves'][0]['DL'])")
  run forgeX_$k 1 nodes ../data/neg/forgeX_$k $DLf
done
run forgeE1 1 nodes ../data/neg/forgeE1 0
[ -d ../data/neg/D02_box30 ] && run D02_box30_as_D03 1 nodes ../data/neg/D02_box30 0
cat $OUT
