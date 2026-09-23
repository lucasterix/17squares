#!/bin/sh
# Driver for the HEURISTIC discovery search (floats; proves nothing). Replay: sh run_search.sh
# Part 1 (already run, stopped after 40 of 60 starts for CPU budget): ch:18:45:5:30 seeds 10000.. -> runs/ch_18_45_5_30.jsonl
# Part 2 below (~15-20 min on 4 cores under load). Output: runs/<family>.jsonl, runs/driver.log.
cd "$(dirname "$0")"
P=/opt/homebrew/bin/python3
export L0=4.76
for spec in "ch:5:30:5:30 15 11000" "ch:30:45:30:45 10 12000" "ch:18:45:2.4:45 15 13000" \
            "sep 12 14000" "same 12 15000" "rowmix 15 16000" "noisy 10 17000" "both45 10 18000" "rand 6 19000" \
            "fix:30:10 5 20000" "fix:20:20 5 20100" "fix:25:5 5 20200" "fix:18.19:2.4 5 20300" "fix:35:15 5 20400" "fix:10:10 5 20500"; do
  set -- $spec
  perl -e 'alarm shift; exec @ARGV' 1500 $P -u xsearch.py "$1" "$2" "$3" "runs/$(echo $1 | tr ':.' '__').jsonl" 4
done
echo SEARCH DRIVER DONE
