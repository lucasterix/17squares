#!/bin/bash
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/F2/sb2-cert/code
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
P=$(cat ../logs/queue2.pid)
while kill -0 $P 2>/dev/null; do sleep 5; done
./run.sh 5400 $PY prod.py ../data/spec_v9.json ../runs/prod_v9.jsonl ../certs/v9 4 12 > ../logs/prod_v9.out 2>&1
echo "prod v9 done $(date)" >> ../logs/queue2.log
$PY mkman.py ../data/spec_v9.json ../runs/prod_v9.jsonl ../data/manifest_v9.json >> ../logs/queue2.log 2>&1
( /usr/bin/time -p ./run.sh 5400 $PY check_cover.py ../data/manifest_v9.json; echo "EXIT=$?" ) > ../logs/check_v9.log 2>&1
echo "checked v9 $(date) $(tail -1 ../logs/check_v9.log)" >> ../logs/queue2.log
