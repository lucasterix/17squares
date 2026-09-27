#!/bin/zsh
# attempt 3, phase 12: redo the 20 wide cells rejected by the checker (17 x box dual solve at large windows -> half
# window; 3 x duplicate certificate from the primary's propagation bug, fixed in bb2.py), then final checks (checker v3
# final binary, six domains) and negctl3.
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s16-e1open
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMBA_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
if [ ! -f runs/STOP_REDO ]; then
  (cd code && /usr/bin/time -p nice -n 5 $PY run_wide.py ../cells_wide_redo.json ../cert/wide.jsonl --stopfile ../runs/STOP_REDO >> ../runs/wide_redo.log 2>&1)
fi
echo REDO_DONE >> runs/wide_redo.log
for d in wide far_chain far_pocket far_low near near_up; do
  f=cert/$d.jsonl; [ $d = far_pocket ] && f=cert/far_pocket_final.jsonl; [ $d = near ] && f=cert/near_final.jsonl
  (/usr/bin/time -p nice -n 5 ./checker/check_e1v3 $d $f > runs/final12_v3_$d.log 2>&1; echo "EXIT $?" >> runs/final12_v3_$d.log)
done
nice -n 5 $PY code/negctl3.py > runs/negctl3_final12.log 2>&1; echo "NEGCTL3 EXIT $?" >> runs/negctl3_final12.log
echo PHASE12_DONE >> runs/wide_redo.log
