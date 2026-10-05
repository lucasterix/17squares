#!/bin/bash
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/F2/sb2-cert/code
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
for spec in "pocket 0.2 0.1" "pocket 0.3 0.1" "pocket 0.1 0.25" "pocket 0.05 0.5" "pocket 0.1 0.5" "word 0.1 0.25" "word 0.05 0.5" "word 0.2 0.2" "all17 0.05 1.5" "all17 0.03 2" "all17 0.075 1" "pocket 0.5 0.05"; do
  ./run.sh 240 $PY g10probe.py $spec Uhi 12 250 >> ../runs/probe_batch2.jsonl 2>>../logs/probe_batch2.err
done
echo DONE >> ../runs/probe_batch2.jsonl
