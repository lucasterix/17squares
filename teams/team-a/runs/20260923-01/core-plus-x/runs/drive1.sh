#!/bin/bash
cd "$(dirname "$0")/.."
P=/opt/homebrew/bin/python3
$P search_plus.py runs/r1_A_core0_corner.jsonl 160 --r 1 --procs 8 --nojb --corner --nob --init struct > runs/r1_A.log 2>&1
$P search_plus.py runs/r1_B_core_corner.jsonl 160 --r 1 --procs 8 --corner --nob --init struct > runs/r1_B.log 2>&1
$P search_plus.py runs/r1_C_plus_corner.jsonl 160 --r 1 --procs 8 --corner --init struct > runs/r1_C.log 2>&1
$P search_plus.py runs/r1_D_plus_nocorner.jsonl 160 --r 1 --procs 8 --init struct > runs/r1_D.log 2>&1
