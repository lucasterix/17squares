#!/bin/zsh
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMBA_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
C=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s12a-strut4/cert
D=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/R/rv-strut4
cd $D
for t in D03u18 D02u18; do
  nice -n 5 $PY code/leafsample.py $C/cert_$t.npz 3 2 3 > logs/leafsample_$t.json 2> logs/leafsample_$t.err; echo "leafsample_$t $?" >> logs/exit_codes_big.txt
  nice -n 5 $PY code/tiling_indep.py $C/cert_$t.npz 200 1 > logs/tiling_$t.json 2> logs/tiling_$t.err; echo "tiling_$t $?" >> logs/exit_codes_big.txt
done
echo DONE >> logs/exit_codes_big.txt
