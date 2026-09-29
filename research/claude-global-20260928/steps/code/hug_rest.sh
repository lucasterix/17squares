#!/bin/bash
for p in "$@"; do set -- $(echo $p | tr ',' ' '); nice -n 3 python3 -u hug_grid.py $1 $2 > log_hug_$1$2.txt 2>&1; done
