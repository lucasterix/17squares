#!/bin/bash
# start (or resume) the n=17 campaign PHASE b (tag camp17b, since 23:25): 4 workers, nice +10, thread limits,
# engine mix3 = 25% v1 / 75% v2 (phase a = tag camp17, 50/50, 23:05-23:25, files kept), 4 start modes.
# Resumable: re-running skips seeds already in runs/camp17b_w<k>.jsonl; CPU accumulates in budget/camp17b_w<k>.json.
# Hard stop: total CPU over budget/*.json >= 50 h, or file C/STOP, or an ALERT.
C=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/C
for k in 0 1 2 3; do
  $C/code/launch.sh camp17b_w$k --tag camp17b --n 17 --rec 4.675530093604550951634 --hittol 1e-7 --engine mix3 \
     --seedbase 2000000 --widx $k --nw 4 --maxhops 40000 --maxfail 800
done
