#!/bin/bash
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/F2/sb1-chart/code
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMBA_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
LB=4.677648294965133; U=4.675530093604551
r(){ nice -n 19 $PY feas.py F1 "$@" >> ../runs/F1.summary 2>&1; }
r $($PY -c "print($LB+1e-4)") 0.15 2 -6 3 60 1
r $($PY -c "print($LB-1e-4)") 0.15 2 -6 3 120 2
r $($PY -c "print($U+5e-4)") 0.15 2 -6 3 120 3
r $($PY -c "print($U+1e-4)") 0.2 6 -6 3 150 4
r $($PY -c "print($U+5e-4)") 0.3 2 -6 3 120 5 10
echo DONE >> ../runs/F1.summary
