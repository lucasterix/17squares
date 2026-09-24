#!/bin/sh
# single-angle strata batch: process p runs its block of the m=5,6,7,8 scans sequentially
p=$1
for m in 5 6 7 8; do node scan.js configs/SA$m-p$p.json >> runs/SA-p$p.out 2>&1; done
