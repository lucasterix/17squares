#!/bin/sh
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s12a-strut4/code
for spec in "0.03 -0.18 0.52 1.23" "0.03 -0.20 0.52 1.23" "0.02 -0.20 0.09 1.665" "0.02 -0.18 0.09 1.665"; do
  set -- $spec
  /usr/bin/time -p $PY search.py $1 $2 ../cert/var_d$1_u$2_t$3.npz 4000000 $3 $4 2>../logs/var_d$1_u$2_t$3.err
  tail -3 ../logs/var_d$1_u$2_t$3.err
done
