#!/bin/bash
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/F2/sb2-cert/code
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
SPECS="../data/spec_v3.json ../data/spec_v6.json ../data/spec_v5.json"
./run.sh 900 $PY handover_tests.py $SPECS > ../runs/handover/results.jsonl 2> ../logs/handover.err
./run.sh 900 $PY pocket_nlp.py ../data/spec_v6.json 60 8 > ../runs/pocket_nlp_v6.json 2>> ../logs/pocket_nlp.err
./run.sh 900 $PY pocket_nlp.py ../data/spec_v5.json 60 9 > ../runs/pocket_nlp_v5.json 2>> ../logs/pocket_nlp.err
./run.sh 900 $PY pocket_nlp.py ../data/spec_v3.json 200 11 > ../runs/pocket_nlp_v3b.json 2>> ../logs/pocket_nlp.err
$PY gen_small_tex.py >> ../logs/final.log 2>&1
$PY gen_tex.py v3 v5 v6 >> ../logs/final.log 2>&1
cd ../tex && nice -n 19 /opt/homebrew/bin/tectonic -C semi_burns.tex > ../logs/tectonic.log 2>&1; echo "tectonic exit $?" >> ../logs/final.log
cd ../code && $PY mkmanifest.py >> ../logs/final.log 2>&1
echo "FINAL2 DONE $(date)" >> ../logs/final.log
