#!/bin/bash
# sweep_heads.sh OUTDIR "fam:node[:ENV=val,ENV=val]" ...
# Evaluate heads on a fresh snapshot copy with the current code (head_eval.py), SWEEP_PAR at a time (default 2).
# Tests have priority over production (production reniced to 19) but are the first victims of the OOM killer
# (oom_score_adj 900), so memory pressure never kills the production run.
L=/home/lucas/s17/17squares/research/claude-global-20260928/steps/local
H=$1; shift; rm -rf $H; mkdir -p $H; cd $L; . .venv/bin/activate
export KLEDDAMAG_SRC=$HOME/s17/kleddamag/bounds/4.66001/global_src LP_SOLVER=simplex CHECK_SAFETY=1e-5
export CG_ROUNDS=1 CG_GAP=0.12 CG_GAP_MIN=-0.01
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMBA_NUM_THREADS=1
PAR=${SWEEP_PAR:-2}                    # Speicher: Produktion (NP=4) ~15 GB + 2 Tests je ~2,5 GB < 22 GB
for p in $(pgrep -f "tbnb.py tbnb_f8_"); do renice -n 19 -p $p >/dev/null; done
for d in tbnb_f8_c3 tbnb_f8_c4; do mkdir -p $H/$d/rows; cp $d/root.json $d/events.jsonl $H/$d/; cp -r $d/lib $H/$d/; done
for x in "$@"; do
  while [ $(jobs -rp | wc -l) -ge $PAR ]; do sleep 5; done
  IFS=: read d n envs <<< "$x"
  ( echo 900 > /proc/self/oom_score_adj; [ -n "$envs" ] && export ${envs//,/ }
    exec python3 -u head_eval.py $H/$d $n > $H/${d}_$n.log 2>&1 ) &
done
wait; echo ALLDONE > $H/DONE
