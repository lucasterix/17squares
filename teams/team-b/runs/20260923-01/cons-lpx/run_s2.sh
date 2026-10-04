#!/bin/sh
# two-angle strata (9;7;1) then (8;8;1): process p runs its blocks sequentially
p=$1
for s in S971 S881; do node scan.js configs/$s-p$p.json >> runs/S2-p$p.out 2>&1; done
