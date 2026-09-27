#!/bin/bash
# a3: remaining exact checks (a4b stage 2-4 combinatorics, stage-5 SAT-branch validity, A4 Lemma 6.1 input) and
# FLOAT validations; run after run_all.sh (needs a4b_npz/ extracted by run_all.sh). Exit codes -> logs/final/exit_codes_extra.txt
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/A/a3-checker
N=/opt/homebrew/bin/node; PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2
: > logs/final/exit_codes_extra.txt
A4B=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/A/a4b-slot-exact
for r in rho0.005_L4 rho0.008_L4 rho0.01_L5; do mkdir -p a4b_npz/$r; unzip -o -q $A4B/cert_bb_$r.npz -d a4b_npz/$r/bb; unzip -o -q $A4B/cert_slot_$r.npz -d a4b_npz/$r/slot; done
run() { local name=$1; shift; nice -n 5 "$@" > logs/final/$name.log 2>&1; echo "$name $?" >> logs/final/exit_codes_extra.txt; }
for t in rho0.005_L4 rho0.008_L4 rho0.01_L5; do run slotcombi_$t $N --max-old-space-size=8000 slotcombi.mjs $t; run slotsat_$t $N --max-old-space-size=8000 slotsat.mjs $t; done
run coresat_r17_1000 $N coresat.mjs rho0.005_L4
run FLOAT_hess_fd_1_100 $PY hess_fd_validate.py 1/100
run FLOAT_hess_fd_1_125 $PY hess_fd_validate.py 1/125
run FLOAT_d4float $PY d4float.py
run d4exact $N d4exact.mjs
run FLOAT_familybins $PY familybins.py
echo ALLDONE >> logs/final/exit_codes_extra.txt
