#!/bin/sh
# Bit-identical replay of selected starts of campaign TB-CA-B5-energy-twoclusters-s503 with the B5 runner
# snapshot (runs/B6/replays/b5snap = runs/B5/runner_snapshot.js + slp_snapshot.js, SHA-256 53b3c020... / 8a27b39a...).
# Purpose: recover the configurations of the non-U values below 4.70 that were not retained in the run's top-12
# (results.jsonl stores sides only). Run from the cons-assembly directory.  FLOAT DISCOVERY.
set -e
for IDX in 18 717 1791 342; do
  node runs/B6/replays/b5snap/assembly.js --family twoclusters --seed 503 --mode energy --Lt 4.69 --Eacc lin --Te 0.0001 \
    --moves 400 --patience 200 --stages 5 --ladder 0.0003 --slpBelow 4.70 --slpLadder \
    --start-index $IDX --starts 1 --out runs/B6/replays/s503-idx$IDX
done
