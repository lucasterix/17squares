#!/bin/bash
cd "$(dirname "$0")/.."
P=/opt/homebrew/bin/python3
$P search_plus.py runs/r0_A_core0.jsonl 160 --r 0 --procs 8 --nojb --corner --nob --init struct > runs/r0_A.log 2>&1
$P search_plus.py runs/r0_B_core.jsonl 160 --r 0 --procs 8 --corner --nob --init struct > runs/r0_B.log 2>&1
$P search_plus.py runs/r0_C_plus.jsonl 160 --r 0 --procs 8 --corner --init struct > runs/r0_C.log 2>&1
