#!/bin/bash
# attempt 3 (replaces checks/checks2): after the 16 region-B primaries of run_m2regB.sh:
# (0) stop run_m2regB.sh before its mpmath loop; (1) fast arb checker on all certified branches + word certificates;
# (2) rerun FAILED branches with cap 100000 (not started after 06:32), arb-check each successful rerun;
# (3) mpmath checker smallest-first (not started after 06:45).
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMBA_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
ME=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4a-atlas-m2
cd $ME
LOG=runs/m2regB.log
while [ $(grep -c "PRIMARY" $LOG) -lt 16 ]; do sleep 2; done
B=$(cat runs/m2regB.pid)
kill $B 2>/dev/null
for p in $(pgrep -f "code/wordcertC_check.py runs/wordcert/wcC_M2full"); do kill $p 2>/dev/null; done
echo "orchestrator4 start $(date); run_m2regB.sh ($B) stopped" >> $LOG
after() { [ $(date +%H%M) -ge $1 ]; }
arbchk() {
  f=$1; tag=$(basename $f .json)
  ok=$($PY -c "import json,sys; print(json.load(open(sys.argv[1]))['ok'])" $f)
  [ "$ok" = "True" ] || { echo "skip ARBCHECK $tag (primary not certified)" >> $LOG; return; }
  /usr/bin/time -p $PY code/wordcertC_check_arb.py $f > runs/wordcert/$tag.arbcheck.log 2> runs/wordcert/$tag.arbcheck.time
  echo "exit $? ARBCHECK $tag $(tail -1 runs/wordcert/$tag.arbcheck.log | cut -c1-200) $(grep -E '^user' runs/wordcert/$tag.arbcheck.time) $(date +%H:%M:%S)" >> $LOG
}
# (1)
for f in $(ls runs/wordcert/wcC_M2full_br*_b33-79_2_a12_a712.json) runs/wordcert/wc2_4.682461_hw10_off1_1000.json runs/wordcert/wc2_4.682975_hw1_off1_1000.json runs/wordcert/wc2_4.683018_hw1_off1_1000.json runs/wordcert/wc2_4.683014_hw1_off1_1000.json runs/wordcert/wc2_4.685293_hw1_off1_1000.json; do
  arbchk $f
done
# (2)
for bits in $(grep -E "^exit 1 PRIMARY" $LOG | sed -E 's/^exit 1 PRIMARY ([0-9]{4}).*/\1/' | sort -u); do
  after 0632 && { echo "no rerun of $bits (after 06:32)" >> $LOG; continue; }
  /usr/bin/time -p $PY code/wordcert_cells.py $bits 33 79/2 12 12 1/100000 100000 > runs/wordcert/m2B_${bits}_rerun.log 2> runs/wordcert/m2B_${bits}_rerun.time
  echo "exit $? PRIMARY $bits $(tail -1 runs/wordcert/m2B_${bits}_rerun.log | cut -c1-240) $(grep -E '^user' runs/wordcert/m2B_${bits}_rerun.time) $(date +%H:%M:%S) (rerun cap 100000)" >> $LOG
  arbchk runs/wordcert/wcC_M2full_br${bits}_b33-79_2_a12_a712.json
done
# (3)
$PY - > runs/wordcert/m2B_check_order.txt <<'PYEOF'
import json, glob
ME = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4a-atlas-m2'
todo = []
for fn in glob.glob(ME + '/runs/wordcert/wcC_M2full_br*_b33-79_2_a12_a712.json'):
    d = json.load(open(fn))
    if d['ok']:
        todo.append((d['stats']['leaves_mv'] + d['stats']['leaves_nv'], fn.split('/')[-1][:-5]))
for n, t in sorted(todo):
    print(t)
PYEOF
for tag in $(cat runs/wordcert/m2B_check_order.txt); do
  if after 0645 || [ -f runs/STOP_M2 ]; then echo "deadline/STOP before mpmath check $tag $(date)" >> $LOG; break; fi
  /usr/bin/time -p $PY code/wordcertC_check.py runs/wordcert/$tag.json > runs/wordcert/$tag.check.log 2> runs/wordcert/$tag.check.time
  echo "exit $? CHECK $tag $(tail -1 runs/wordcert/$tag.check.log | cut -c1-200) $(grep -E '^user' runs/wordcert/$tag.check.time) $(date +%H:%M:%S)" >> $LOG
done
echo "orchestrator4 done $(date)" >> $LOG
