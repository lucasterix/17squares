#!/bin/bash
# rv-bisector chain 3 (after chain 2): re-run the debug-compared tightest roots under the corrected criteria (dual feasibility
# + penalty only; checker pen >= centre pen), plus the second-tightest root of each file without branched LPs.
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMBA_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
G=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4b-l3-cantrell
R=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/R/rv-bisector
cd $R
run() { echo "== $1 $(date +%T)" >> runs/chain3.log; }
run l3loc_dbg2;   nice -n 10 $PY code/spot_check.py $G/cert/l3bf_49_50_355_365.jsonl l3loc --roots 274 --samples 2 --no-branched --debug runs/nc/dbg_l3loc.txt > runs/spot_l3loc_dbg2.log 2>&1; echo "exit $?" >> runs/spot_l3loc_dbg2.log
run archfar_dbg2; nice -n 10 $PY code/spot_check.py $G/cert/archbf_far_family_ok.jsonl archfar --roots 201 --samples 2 --no-branched --debug runs/nc/dbg_archfar.txt > runs/spot_archfar_dbg2.log 2>&1; echo "exit $?" >> runs/spot_archfar_dbg2.log
run l3far_dbg2;   nice -n 10 $PY code/spot_check.py $G/cert/l3bf_far_family_ok.jsonl l3far --roots 4676 --samples 2 --no-branched --debug runs/nc/dbg_l3far.txt > runs/spot_l3far_dbg2.log 2>&1; echo "exit $?" >> runs/spot_l3far_dbg2.log
run archfar_tight; nice -n 10 $PY code/spot_check.py $G/cert/archbf_far_family_ok.jsonl archfar --roots tightest:3 --samples 2 --no-branched > runs/spot_archfar_tight.log 2>&1; echo "exit $?" >> runs/spot_archfar_tight.log
run l3far_tight;  nice -n 10 $PY code/spot_check.py $G/cert/l3bf_far_family_ok.jsonl l3far --roots tightest:3 --samples 2 --no-branched > runs/spot_l3far_tight.log 2>&1; echo "exit $?" >> runs/spot_l3far_tight.log
run done; touch runs/chain3.done
