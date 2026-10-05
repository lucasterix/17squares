#!/bin/bash
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/F2/sb2-cert/code
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
./run.sh 5400 $PY prod.py ../data/spec_v8.json ../runs/prod_v8.jsonl ../certs/v8 4 12 > ../logs/prod_v8.out 2>&1
echo "prod v8 done $(date)" >> ../logs/queue2.log
$PY mkman.py ../data/spec_v8.json ../runs/prod_v8.jsonl ../data/manifest_v8.json >> ../logs/queue2.log 2>&1
( /usr/bin/time -p ./run.sh 5400 $PY check_cover.py ../data/manifest_v8.json; echo "EXIT=$?" ) > ../logs/check_v8.log 2>&1
echo "checked v8 $(date) $(tail -1 ../logs/check_v8.log)" >> ../logs/queue2.log
