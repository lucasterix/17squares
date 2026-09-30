#!/bin/bash
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/F2/sb2-cert/code
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
SPECS="../data/spec_v3.json ../data/spec_v6.json ../data/spec_v5.json ../data/spec_v8.json ../data/spec_v9.json"
./run.sh 1200 $PY nc.py ../data/manifest_v8.json ../runs/nc_v8 > ../logs/nc_v8.log 2>&1
./run.sh 1200 $PY nc.py ../data/manifest_v9.json ../runs/nc_v9 > ../logs/nc_v9.log 2>&1
./run.sh 600 $PY famcov2.py $SPECS > ../runs/famcov_union.json 2> ../logs/famcov2.err
./run.sh 900 $PY handover_tests.py $SPECS > ../runs/handover/results.jsonl 2> ../logs/handover.err
for W in 1/20 1/25 1/40; do ./run.sh 900 $PY famnodes.py $W 1 0.01 $SPECS off=0.5 >> ../runs/famnodes_all.jsonl 2>> ../logs/famnodes.err; done
./run.sh 900 $PY famnodes.py 1/20 1 0.01 $SPECS >> ../runs/famnodes_all.jsonl 2>> ../logs/famnodes.err
./run.sh 900 $PY pocket_nlp.py ../data/spec_v8.json 60 12 > ../runs/pocket_nlp_v8.json 2>> ../logs/pocket_nlp.err
./run.sh 900 $PY pocket_nlp.py ../data/spec_v9.json 60 13 > ../runs/pocket_nlp_v9.json 2>> ../logs/pocket_nlp.err
echo "FINAL3 DONE $(date)" >> ../logs/final.log
