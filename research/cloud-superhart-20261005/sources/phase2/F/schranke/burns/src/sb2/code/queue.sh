#!/bin/bash
# sequential queue (one compute process at a time), started after the v6/v5 production chain
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/F2/sb2-cert/code
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
P=$(cat ../logs/prod_v56.pid)
while kill -0 $P 2>/dev/null; do sleep 5; done
echo "Q start $(date)" >> ../logs/queue.log
for v in v6 v5; do
  $PY mkman.py ../data/spec_$v.json ../runs/prod_$v.jsonl ../data/manifest_$v.json >> ../logs/queue.log 2>&1
  ( /usr/bin/time -p ./run.sh 5400 $PY check_cover.py ../data/manifest_$v.json; echo "EXIT=$?" ) > ../logs/check_$v.log 2>&1
  echo "checked $v $(date) $(tail -1 ../logs/check_$v.log)" >> ../logs/queue.log
done
./run.sh 7200 $PY prod.py ../data/spec_v7.json ../runs/prod_v7.jsonl ../certs/v7 4 12 > ../logs/prod_v7.out 2>&1
echo "prod v7 done $(date)" >> ../logs/queue.log
$PY mkman.py ../data/spec_v7.json ../runs/prod_v7.jsonl ../data/manifest_v7.json >> ../logs/queue.log 2>&1
( /usr/bin/time -p ./run.sh 5400 $PY check_cover.py ../data/manifest_v7.json; echo "EXIT=$?" ) > ../logs/check_v7.log 2>&1
echo "checked v7 $(date) $(tail -1 ../logs/check_v7.log)" >> ../logs/queue.log
echo "Q done $(date)" >> ../logs/queue.log
