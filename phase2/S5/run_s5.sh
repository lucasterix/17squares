#!/bin/bash
# S5 (phase 2): evaluation of campaign C AFTER the user-ordered stop at the start of wave 1.
# Usage: bash run_s5.sh   (run only when no phase1/C/code/worker.py process is alive)
# - pathpolish ignores phase1/C/STOP via C1_STOP_PATH (the STOP file stays in place as the record),
#   keeps the 200 CPU-h campaign cap (C1_BUDGET_H=200) and books its CPU to C/budget/pathpolish_w0.json
# - then compare_catalogue.py, manifest.py and the phase-2 statistics s5_stats.py
set -u
WS=/Users/lucas/Documents/ChatGPT/maths/17squares-solo
C=$WS/phase1/C
PY=$WS/phase1/venv/bin/python
OUT=$WS/phase2/S5
if pgrep -f "phase1/C/code/worker.py" > /dev/null; then echo "workers still alive - abort"; exit 2; fi
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2 NUMBA_NUM_THREADS=2
export C1_STOP_PATH=$OUT/NO_STOP_FOR_PATHPOLISH C1_BUDGET_H=200
cd $C/code
echo "pathpolish start $(date)" | tee -a $OUT/run_s5.log
/usr/bin/time -p $PY pathpolish.py --skipnear 4.6755301,4.6776483 $C/runs/camp17b_w*_path.jsonl $C/runs/camp17c_w*_path.jsonl >> $OUT/pathpolish.log 2>&1
echo "pathpolish exit $? $(date)" | tee -a $OUT/run_s5.log
$PY compare_catalogue.py > $OUT/compare_catalogue.log 2>&1; echo "compare exit $?" | tee -a $OUT/run_s5.log
$PY $OUT/manifest_c_nobudget.py > $OUT/manifest.log 2>&1; echo "manifest exit $?" | tee -a $OUT/run_s5.log
$PY $OUT/s5_stats.py > $OUT/s5_stats.log 2>&1; echo "stats exit $?" | tee -a $OUT/run_s5.log
echo "S5 done $(date)" | tee -a $OUT/run_s5.log
