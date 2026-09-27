#!/bin/zsh
# attempt 3, phase 13: cell 1025 (rejected by the checker at w=1/2: box dual solve) re-run at 1/4 (fallback 1/5), then
# the final wide check; if the check still rejects, cell 1025 is removed again (keeps the far_low window 1/10) and the
# check is repeated.
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s16-e1open
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMBA_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
while ! grep -q PHASE12_DONE runs/wide_redo.log 2>/dev/null; do sleep 10; done
(cd code && /usr/bin/time -p nice -n 5 $PY run_wide.py ../cells_wide_redo2.json ../cert/wide.jsonl >> ../runs/wide_redo.log 2>&1)
(/usr/bin/time -p nice -n 5 ./checker/check_e1v3 wide cert/wide.jsonl > runs/final13_v3_wide.log 2>&1; echo "EXIT $?" >> runs/final13_v3_wide.log)
if ! grep -q "EXIT 0" runs/final13_v3_wide.log; then
  $PY -c "
import json
D='/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s16-e1open/'
L=[l for l in open(D+'cert/wide.jsonl') if l.strip() and json.loads(l)['cell']!=1025]
open(D+'cert/wide.jsonl','w').write(''.join(L))"
  echo "cell 1025 removed after a second rejection" >> runs/wide_redo.log
  (/usr/bin/time -p nice -n 5 ./checker/check_e1v3 wide cert/wide.jsonl > runs/final13_v3_wide.log 2>&1; echo "EXIT $?" >> runs/final13_v3_wide.log)
fi
echo PHASE13_DONE >> runs/wide_redo.log
