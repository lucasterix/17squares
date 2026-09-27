#!/bin/bash
# attempt 3: exact-pattern word certificates (primary wordcert2.py, checker wordcert_check.py) + negative controls
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMBA_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
ME=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4a-atlas-m2
cd $ME
LOG=runs/wordcert.log
echo "wordcert start $(date)" >> $LOG
chk() {  # cert tag
  /usr/bin/time -p $PY code/wordcert_check.py runs/wordcert/$1.json > runs/wordcert/$1.check.log 2> runs/wordcert/$1.check.time
  echo "exit $? CHECK $1 $(tail -1 runs/wordcert/$1.check.log | cut -c1-200) $(grep -E '^user' runs/wordcert/$1.check.time) $(date +%H:%M:%S)" >> $LOG
}
# 1. independent check of X000 +-10 deg (1277 leaves)
chk wc2_4.682461_hw10_off1_1000
[ -f runs/STOP_WC ] && exit 0
# 2. negative controls on the X000 +-1 deg certificate (89 leaves)
$PY code/wordcert_check.py runs/wordcert/wc2_4.682461_hw1_off1_1000.json --target 4.682561 > runs/wordcert/nc_target.log 2>&1
echo "exit $? NC target L_X000+1e-4 (must be 1): $(tail -1 runs/wordcert/nc_target.log | cut -c1-160)" >> $LOG
$PY code/wordcert_check.py runs/wordcert/wc2_4.682461_hw1_off1_1000.json --tamper 0 > runs/wordcert/nc_tamper0.log 2>&1
echo "exit $? NC tamper leaf 0 (must be 1): $(tail -1 runs/wordcert/nc_tamper0.log | cut -c1-160)" >> $LOG
$PY -c "
import json; d=json.load(open('runs/wordcert/wc2_4.682461_hw1_off1_1000.json')); d['tree']=d['tree'][:-1]; json.dump(d,open('runs/wordcert/nc_trunc.json','w'))"
$PY code/wordcert_check.py runs/wordcert/nc_trunc.json > runs/wordcert/nc_trunc.log 2>&1
echo "exit $? NC truncated tree (must be 1): $(tail -1 runs/wordcert/nc_trunc.log | cut -c1-160)" >> $LOG
[ -f runs/STOP_WC ] && exit 0
# 3. B012 +-1 deg check (certificate from the probe run)
chk wc2_4.682975_hw1_off1_1000
[ -f runs/STOP_WC ] && exit 0
# 4. remaining tier-1 levels without a closed word (4 groups) and the kinked h-word level 4.683014: +-1 deg
for key in 4.683018 4.683507 4.685293 4.683014; do
  /usr/bin/time -p $PY code/wordcert2.py $key 1 1/1000 30000 > runs/wordcert/prim_$key.log 2> runs/wordcert/prim_$key.time
  echo "exit $? PRIMARY $key $(tail -1 runs/wordcert/prim_$key.log | cut -c1-260) $(grep -E '^user' runs/wordcert/prim_$key.time) $(date +%H:%M:%S)" >> $LOG
  [ -f runs/STOP_WC ] && exit 0
done
for key in 4.683018 4.683507 4.685293 4.683014; do
  if grep -q CERTIFIED runs/wordcert/prim_$key.log; then chk wc2_${key}_hw1_off1_1000; fi
  [ -f runs/STOP_WC ] && exit 0
done
echo "wordcert done $(date)" >> $LOG
