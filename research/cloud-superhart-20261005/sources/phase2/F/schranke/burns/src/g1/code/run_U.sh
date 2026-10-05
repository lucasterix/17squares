#!/bin/bash
# run_U.sh TAG CAP_CPU_S WALL_S : Route U (untie at the sibling root) on the pilot sibling TAG, capped by process group
G=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G2/g1-burns-pilot
PY1=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMBA_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
export SB_MAXPIECES=${SB_MAXPIECES:-80} SB_DEPTH=${SB_DEPTH:-16} E3_AUTO_SECS=${E3_AUTO_SECS:-8}
R=$G/runs/${RUNPFX:-U}_$1; mkdir -p $R; export SB_FAILDUMP=$R/failed_pieces.jsonl SB_FAR_DEPTH=${SB_FAR_DEPTH:-3}
cd $G/code
# the script's own budget (argument 3 of route_u.py) stops launching new survivors at 95 % of the cap
exec nice -n 19 $PY1 $G/code/capped_run.py $2 $3 $R/capped.json -- $PY1 -u $G/code/route_u.py $1 $R $(python3 -c "print(int($2*0.95))")
