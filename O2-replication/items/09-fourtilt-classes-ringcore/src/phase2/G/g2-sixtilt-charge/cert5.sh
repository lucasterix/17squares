#!/bin/zsh
# usage: cert5.sh <fullpass pass .npz with positive exact surplus> <ext.json> <alpha_rad> <name>
# make certificate -> path A (all intervals) -> path B (all intervals, S8 pathb.py) -> compare -> path-B class check
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g2-sixtilt-charge
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
PASS=$1; EXT=$2; AR=$3; NAME=$4
./run.sh 600 src/make_cert.py --T 11689/2500 --alpha 5.0 --alpha_rad $AR --mode A --ns 14 --wi $PASS --ext $EXT --out certs/$NAME.json
echo "make_cert exit $?"
./run.sh 900 src/verify_class_a.py certs/$NAME.json --out out/verA_$NAME.jsonl > logs/verA_$NAME.out 2>&1
echo "verA exit $?"; tail -c 400 logs/verA_$NAME.out
./run.sh 7000 src/s8copy/pathb.py --cert certs/$NAME.json --out out/verB_$NAME.jsonl > logs/verB_$NAME.out 2>&1
echo "verB exit $?"
$PY src/pathb_compare.py compare out/verA_$NAME.jsonl out/verB_$NAME.jsonl certs/$NAME.json
echo "compare exit $?"
$PY src/pathb_class_check.py certs/$NAME.json out/verB_$NAME.jsonl
echo "classcheck exit $?"
echo "== cert5 done"
