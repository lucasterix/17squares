#!/bin/bash
# rv-bisector chain 2: spot-checks (with checker-debug comparison on the tightest roots) then checker-variant negative controls
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMBA_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
G=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4b-l3-cantrell
R=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/R/rv-bisector
cd $R
run() { echo "== $1 $(date +%T)" >> runs/chain2.log; }
run spot_l3loc_dbg;  nice -n 10 $PY code/spot_check.py $G/cert/l3bf_49_50_355_365.jsonl l3loc --roots 274 --samples 3 --debug runs/nc/dbg_l3loc.txt > runs/spot_l3loc_dbg.log 2>&1; echo "exit $?" >> runs/spot_l3loc_dbg.log
run spot_archfar_dbg; nice -n 10 $PY code/spot_check.py $G/cert/archbf_far_family_ok.jsonl archfar --roots 201 --samples 2 --debug runs/nc/dbg_archfar.txt > runs/spot_archfar_dbg.log 2>&1; echo "exit $?" >> runs/spot_archfar_dbg.log
run spot_l3far_dbg;  nice -n 10 $PY code/spot_check.py $G/cert/l3bf_far_family_ok.jsonl l3far --roots 4676 --samples 2 --debug runs/nc/dbg_l3far.txt > runs/spot_l3far_dbg.log 2>&1; echo "exit $?" >> runs/spot_l3far_dbg.log
run spot_l3loc_tight; nice -n 10 $PY code/spot_check.py $G/cert/l3bf_49_50_355_365.jsonl l3loc --roots tightest:3 --samples 2 --no-branched > runs/spot_l3loc_tight.log 2>&1; echo "exit $?" >> runs/spot_l3loc_tight.log
run spot_rand; nice -n 10 $PY code/spot_check.py $G/cert/l3bf_49_50_355_365.jsonl l3loc --roots random:3 --samples 2 --no-branched --seed 11 > runs/spot_l3loc_rand.log 2>&1; echo "exit $?" >> runs/spot_l3loc_rand.log
nice -n 10 $PY code/spot_check.py $G/cert/l3bf_far_family_ok.jsonl l3far --roots random:3 --samples 2 --no-branched --seed 12 > runs/spot_l3far_rand.log 2>&1; echo "exit $?" >> runs/spot_l3far_rand.log
nice -n 10 $PY code/spot_check.py $G/cert/archbf_far_family_ok.jsonl archfar --roots random:3 --samples 2 --no-branched --seed 13 > runs/spot_archfar_rand.log 2>&1; echo "exit $?" >> runs/spot_archfar_rand.log
touch runs/spot.done
# ---- checker-variant controls (local L3 file unless noted)
C=$G/cert/l3bf_49_50_355_365.jsonl
for v in v0_orig v1_w02 v2_axisswap v3_negbar v4_nofudge v6_bigfudge; do
  run $v; /usr/bin/time -p nice -n 10 code/nc/$v --fail-fast $C > runs/nc/$v.out 2> runs/nc/$v.err; echo "RC=$?" >> runs/nc/$v.out
done
A=$G/cert/archbf_far_family_ok.jsonl
for v in a0_orig a1_w1 a2_axisswap; do
  run $v; /usr/bin/time -p nice -n 10 code/nc/$v --fail-fast --partial $A > runs/nc/$v.out 2> runs/nc/$v.err; echo "RC=$?" >> runs/nc/$v.out
done
run done; touch runs/chain2.done
