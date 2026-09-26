#!/bin/bash
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMBA_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
D=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/R/rv-window-pocket
cd $D/code
/usr/bin/time -p nice -n 5 $PY rv_spot.py $D/runs/rv_spot_w8_v2.json --leaf-ids 267,268,271,272,278,279,284,285 --ident --refine-w 32 --budget 200000 --cpu-cap 1200 > $D/logs/rv_spot_w8_v2.log 2>&1
echo "w8 exit=$?" >> $D/runs/spot_chain_status.txt
/usr/bin/time -p nice -n 5 $PY rv_spot.py $D/runs/rv_spot_sample150.json --sample 150 --seed 20260926 --budget 60000 --cpu-cap 900 > $D/logs/rv_spot_sample150.log 2>&1
echo "sample150 exit=$?" >> $D/runs/spot_chain_status.txt
echo DONE >> $D/runs/spot_chain_status.txt
