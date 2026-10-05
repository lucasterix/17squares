#!/bin/bash
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/F2/sb2-cert/code
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
for spec in "0.05 0.75 0 0 60" "0.05 1 0 0 80" "0.03 1 0 0 80" "0.05 0.5 -1 0 60" "0.05 0.5 0 0.5 60" "0.05 0.5 0.5 1 60" "0.05 0.5 -4 -3 60" "0.05 1.5 0 0 80" "0.03 2 0 0 80"; do
  ./run.sh 300 $PY ptube.py $spec Uhi b1 >> ../runs/ptube_batch1.jsonl 2>>../logs/ptube_batch1.err
done
echo DONE >> ../runs/ptube_batch1.jsonl
