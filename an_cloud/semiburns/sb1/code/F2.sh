#!/bin/bash
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/F2/sb1-chart/code
while ! grep -q DONE ../runs/F1.summary 2>/dev/null; do sleep 15; done
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMBA_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
U=4.675530093604551
SB1_FEAS_FILTER=atl4.675530 SB1_FEAS_NOISE=0.2 nice -n 19 $PY feas.py F2 $($PY -c "print($U+1e-4)") 0.2 6 -6 3 30 7 >> ../runs/F2.summary 2>&1
SB1_FEAS_FILTER=atl4.675530 SB1_FEAS_NOISE=0.2 nice -n 19 $PY feas.py F2 $($PY -c "print($U+5e-4)") 0.15 2 -6 3 30 8 >> ../runs/F2.summary 2>&1
SB1_FEAS_FILTER=atl4.675530 SB1_FEAS_NOISE=0.2 nice -n 19 $PY feas.py F2 $($PY -c "print($U+5e-4)") 0.1 1 -9.25 3 30 9 >> ../runs/F2.summary 2>&1
SB1_FEAS_FILTER=atl4.675530 SB1_FEAS_NOISE=0.2 nice -n 19 $PY feas.py F2 $($PY -c "print($U+6e-4)") 0.1 1 -9.25 3 30 10 >> ../runs/F2.summary 2>&1
echo DONE >> ../runs/F2.summary
