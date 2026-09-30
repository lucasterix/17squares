#!/bin/bash
# final FLOAT/support runs + tex (sequential). usage: final.sh "v3 v6 v5 v7"   (verified layers)
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/F2/sb2-cert/code
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
LAYERS="$1"
SPECS=""; for v in $LAYERS; do SPECS="$SPECS ../data/spec_$v.json"; done
./run.sh 600 $PY famcov2.py $SPECS > ../runs/famcov_union.json 2> ../logs/famcov2.err
mkdir -p ../runs/handover
./run.sh 900 $PY handover_tests.py $SPECS > ../runs/handover/results.jsonl 2> ../logs/handover.err
./run.sh 1500 $PY pocket_nlp.py ../data/spec_v3.json 60 7 > ../runs/pocket_nlp_v3.json 2> ../logs/pocket_nlp.err
$PY gen_small_tex.py >> ../logs/final.log 2>&1
$PY gen_tex.py $LAYERS >> ../logs/final.log 2>&1
cd ../tex && nice -n 19 /opt/homebrew/bin/tectonic -C semi_burns.tex > ../logs/tectonic.log 2>&1; echo "tectonic exit $?" >> ../logs/final.log
cd ../code && $PY mkmanifest.py >> ../logs/final.log 2>&1
echo "FINAL DONE $(date)" >> ../logs/final.log
