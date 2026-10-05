#!/bin/bash
# run_T.sh TAG CAP_CPU_S WALL_S [MAXNODES]: production tbnb (LP + CG + LP_TUNE, as on local-results) on the pilot sibling TAG
G=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G2/g1-burns-pilot
VENV=/Users/lucas/s17/17squares/research/claude-global-20260928/steps/local/.venv/bin/python3
export KLEDDAMAG_SRC=/Users/lucas/s17/kleddamag/bounds/4.66001/global_src
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMBA_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
export LP_SOLVER=simplex CHECK_SAFETY=1e-5
export CG_ROUNDS=${CG_ROUNDS:-2} CG_R2_RULE=a CG_R2_MAXGAP=0.03 CG_GAP=${CG_GAP:-0.12} CG_GAP_MIN=-0.01 LP_TUNE=1
R=$G/runs/${RUNPFX:-T}_$1
cd $G/code/${PROD:-prod}
exec nice -n 19 $VENV $G/code/capped_run.py $2 $3 $R/summary.json -- $VENV -u tbnb.py $R 1 ${4:-1000000}
