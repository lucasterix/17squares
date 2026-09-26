#!/bin/bash
# (revised 20:30) after run_w15c.sh: check_w15gap on pocket [45,50.5] + chain [50.625,58], then controls, then tex numbers
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S4/s42-burns
while ! grep -q DONE runs/run_w15c.log 2>/dev/null; do sleep 30; done
date
( /usr/bin/time -p ./checker/check_w15gap cert_w15/pocket.jsonl cert_w15/chain8.jsonl; echo "exit $?" ) > runs/check_w15_full.log 2>&1
date
cd code
/usr/bin/time -p /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python nc_w15.py > ../runs/nc_w15.log 2>&1
/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python gen_w15.py > ../runs/gen_w15.log 2>&1
date
echo DONE
