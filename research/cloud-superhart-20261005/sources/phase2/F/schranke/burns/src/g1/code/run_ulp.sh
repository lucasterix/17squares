#!/bin/bash
# run_ulp.sh RUNDIR CAP_CPU_S [MAXNODES] : untied charge LP (bnb2, production copy; no CG in bnb2) on RUNDIR/root.json
G=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G2/g1-burns-pilot
VENV=/Users/lucas/s17/17squares/research/claude-global-20260928/steps/local/.venv/bin/python3
export KLEDDAMAG_SRC=/Users/lucas/s17/kleddamag/bounds/4.66001/global_src KEEP=keep_orbits_v1.pkl LP_SOLVER=simplex CHECK_SAFETY=1e-5
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMBA_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
cd $G/code/prod
exec nice -n 19 $VENV $G/code/capped_run.py $2 $(( $2 * 3 )) $1/summary.json -- $VENV -u bnb2.py $1 1 ${3:-1}
