#!/bin/bash
# rv-bisector: independent spot-checks (mpmath point part + HiGHS box sampling + branched-vs-bisector) on the tightest and random roots
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMBA_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
G=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4b-l3-cantrell
R=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/R/rv-bisector
cd $R
nice -n 10 $PY code/spot_check.py $G/cert/l3bf_49_50_355_365.jsonl l3loc --roots tightest:3 --samples 3 > runs/spot_l3loc_tight.log 2>&1; echo "exit $?" >> runs/spot_l3loc_tight.log
nice -n 10 $PY code/spot_check.py $G/cert/archbf_far_family_ok.jsonl archfar --roots tightest:3 --samples 3 > runs/spot_archfar_tight.log 2>&1; echo "exit $?" >> runs/spot_archfar_tight.log
nice -n 10 $PY code/spot_check.py $G/cert/l3bf_far_family_ok.jsonl l3far --roots tightest:2 --samples 3 > runs/spot_l3far_tight.log 2>&1; echo "exit $?" >> runs/spot_l3far_tight.log
nice -n 10 $PY code/spot_check.py $G/cert/l3bf_49_50_355_365.jsonl l3loc --roots random:3 --samples 2 --no-branched --seed 11 > runs/spot_l3loc_rand.log 2>&1; echo "exit $?" >> runs/spot_l3loc_rand.log
nice -n 10 $PY code/spot_check.py $G/cert/l3bf_far_family_ok.jsonl l3far --roots random:3 --samples 2 --no-branched --seed 12 > runs/spot_l3far_rand.log 2>&1; echo "exit $?" >> runs/spot_l3far_rand.log
nice -n 10 $PY code/spot_check.py $G/cert/archbf_far_family_ok.jsonl archfar --roots random:3 --samples 2 --no-branched --seed 13 > runs/spot_archfar_rand.log 2>&1; echo "exit $?" >> runs/spot_archfar_rand.log
touch runs/spot.done
