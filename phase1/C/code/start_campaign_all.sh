#!/bin/bash
# PHASE c (26 Sep 2026, after strand A finished; user approval: "C auf allen Kernen ... ~12 Stunden"):
#   hard total budget raised to 200 CPU-h (the user's original strand-C frame), 9 workers (1 core kept free):
#   - camp17b w0-w3 resumed (same tag/seeds/engine mix3 as phase b; resumable, finished seeds are skipped)
#   - camp17c w0-w4 new (seedbase 3000000, engine mix3, 4 start modes as before)
#   Engine code (core.py/engine.py/polish.py/admit.py) unchanged; only worker.py reads C1_BUDGET_H.
#   Stop everything: touch C/STOP.  Status: C/STATUS.md, C/BUDGET.md, bash C/code/monitor.sh
export C1_BUDGET_H=200
C=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/C
for k in 0 1 2 3; do
  $C/code/launch.sh camp17b_w$k --tag camp17b --n 17 --rec 4.675530093604550951634 --hittol 1e-7 --engine mix3 \
     --seedbase 2000000 --widx $k --nw 4 --maxhops 40000 --maxfail 800
done
for k in 0 1 2 3 4; do
  $C/code/launch.sh camp17c_w$k --tag camp17c --n 17 --rec 4.675530093604550951634 --hittol 1e-7 --engine mix3 \
     --seedbase 3000000 --widx $k --nw 5 --maxhops 40000 --maxfail 800
done
