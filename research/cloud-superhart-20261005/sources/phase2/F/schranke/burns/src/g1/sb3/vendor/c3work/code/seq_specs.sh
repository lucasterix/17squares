#!/bin/bash
for s in "$@"; do timeout 7200 python3 -u profile_lp.py $s > log_${s%.json}.txt 2>&1; done
