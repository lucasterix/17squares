#!/bin/bash
# attempt 3, batch 2: v2 primaries (+-1 deg) for the 4-group tier-1 levels, then second-checker runs, smallest first.
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMBA_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
ME=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4a-atlas-m2
cd $ME
LOG=runs/wordcert.log
echo "wordcert batch2 start $(date)" >> $LOG
for key in 4.683018 4.683507 4.685293 4.683014; do
  /usr/bin/time -p $PY code/wordcert2.py $key 1 1/1000 30000 > runs/wordcert/prim_$key.log 2> runs/wordcert/prim_$key.time
  echo "exit $? PRIMARY $key $(tail -1 runs/wordcert/prim_$key.log | cut -c1-260) $(grep -E '^user' runs/wordcert/prim_$key.time) $(date +%H:%M:%S)" >> $LOG
  [ -f runs/STOP_WC ] && exit 0
done
# checks, smallest leaf count first
$PY - > runs/wordcert/check_order.txt <<'PYEOF'
import json, glob
ME = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4a-atlas-m2'
todo = []
for fn in glob.glob(ME + '/runs/wordcert/wc2_*_hw1_off1_1000.json'):
    d = json.load(open(fn))
    if d['ok'] and not fn.endswith('wc2_4.682461_hw1_off1_1000.json'):
        todo.append((d['stats']['leaves_mv'] + d['stats']['leaves_nv'], fn.split('/')[-1][:-5]))
for n, t in sorted(todo):
    print(t)
PYEOF
for tag in $(cat runs/wordcert/check_order.txt); do
  if [ -f runs/STOP_WC ]; then echo "STOP before check $tag $(date)" >> $LOG; exit 0; fi
  /usr/bin/time -p $PY code/wordcert_check.py runs/wordcert/$tag.json > runs/wordcert/$tag.check.log 2> runs/wordcert/$tag.check.time
  echo "exit $? CHECK $tag $(tail -1 runs/wordcert/$tag.check.log | cut -c1-200) $(grep -E '^user' runs/wordcert/$tag.check.time) $(date +%H:%M:%S)" >> $LOG
done
echo "wordcert batch2 done $(date)" >> $LOG
