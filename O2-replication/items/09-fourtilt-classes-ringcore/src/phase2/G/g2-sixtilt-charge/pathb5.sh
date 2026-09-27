#!/bin/zsh
# path B for certs/fourtilt_5deg_V.json on ALL 2048 intervals (S8 pathb.py needs an explicit --only list), then compare
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g2-sixtilt-charge
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
NAME=fourtilt_5deg_V
ALL=$($PY -c "print(','.join(str(i) for i in range(2048)))")
./run.sh 7000 src/s8copy/pathb.py --cert certs/$NAME.json --only $ALL --out out/verB_$NAME.jsonl > logs/verB_$NAME.out 2>&1
echo "verB exit $?"
$PY src/pathb_compare.py compare out/verA_$NAME.jsonl out/verB_$NAME.jsonl certs/$NAME.json | tail -c 600
echo "compare exit $?"
$PY src/pathb_class_check.py certs/$NAME.json out/verB_$NAME.jsonl
echo "classcheck exit $?"
echo "== pathb5 done"
