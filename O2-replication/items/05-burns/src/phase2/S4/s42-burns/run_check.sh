#!/bin/bash
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S4/s42-burns
date
/usr/bin/time -p ./checker/check cert/pocket.jsonl cert/chain.jsonl cert/pocketfar.jsonl cert/chainfar.jsonl > runs/check_full.log 2> runs/check_full.err
echo "exit $?" >> runs/check_full.log
date
