#!/bin/bash
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s12c-slide4
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2 NUMBA_NUM_THREADS=2 VECLIB_MAXIMUM_THREADS=2
for pair in "cert/SA_d03_c14.npz SA_d03_c14" "cert/SB_d03_u16_c14_w.npz SB_d03_u16_c14_w"; do
  set -- $pair
  n=$(basename $1 .npz)
  /usr/bin/time -p $PY code/check1.py $1 $2 > logs/check1_$n.json 2> logs/check1_$n.time
  echo "check1 $n exit $?" >> logs/exit_codes.txt
done
