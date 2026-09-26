#!/bin/bash
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMBA_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
D=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/R/rv-window-pocket
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S3/s3-repairs/b3
: > $D/runs/v2_exitcodes.txt
for pair in "A tree_A" "B3 tree_B3" "C tree_C" "D tree_D" "NT_A treeNT_A" "NT_B treeNT_B" "NT_C treeNT_C"; do
  set -- $pair
  /usr/bin/time -p nice -n 5 $PY check_tree_v2.py --tree $1 inputs/$2.json --summary $D/runs/rerun_v2_$2.json > $D/logs/rerun_v2_$2.log 2>&1
  echo "$1 $2 exit=$?" >> $D/runs/v2_exitcodes.txt
done
echo DONE >> $D/runs/v2_exitcodes.txt
