#!/bin/bash
# Checkpoint every 5 minutes until the design workflow writes its output file, then once more.
OUT=/private/tmp/claude-501/-Users-lucas-Documents-famora-QPR/2738d2bd-fe5d-4145-8fbd-47cb8c86561e/tasks/w2adxew7z.output
P=/Users/lucas/Documents/ChatGPT/maths/17squares-solo
for i in $(seq 1 96); do
  /opt/homebrew/bin/python3 $P/tools/checkpoint.py > $P/checkpoints/last_run.log 2>&1
  [ -s "$OUT" ] && break
  sleep 300
done
/opt/homebrew/bin/python3 $P/tools/checkpoint.py > $P/checkpoints/last_run.log 2>&1
echo "checkpoint loop finished $(date)"
