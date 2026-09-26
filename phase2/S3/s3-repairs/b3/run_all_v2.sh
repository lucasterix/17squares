#!/bin/bash
# full replay of the 7 certificate trees with check_tree_v2.py (theorem mode, no options)
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2 NUMBA_NUM_THREADS=2 VECLIB_MAXIMUM_THREADS=2
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S3/s3-repairs/b3
: > runs/v2_exitcodes.txt
for pair in "A tree_A" "B3 tree_B3" "C tree_C" "D tree_D" "NT_A treeNT_A" "NT_B treeNT_B" "NT_C treeNT_C"; do
  set -- $pair
  /usr/bin/time -l $PY check_tree_v2.py --tree $1 inputs/$2.json --summary runs/v2_$2.json > runs/v2_$2.log 2>&1
  ec=$?
  echo "$1 $2 exit=$ec" >> runs/v2_exitcodes.txt
done
echo DONE >> runs/v2_exitcodes.txt
