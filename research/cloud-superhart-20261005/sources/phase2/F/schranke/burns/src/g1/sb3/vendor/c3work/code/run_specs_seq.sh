#!/bin/bash
for s in "$@"; do nice -n 3 python3 -u tied_dual.py $s > log_${s%.json}.txt 2>&1; done
