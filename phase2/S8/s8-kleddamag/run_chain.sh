#!/bin/bash
# Sequential chain of heavy jobs for S8 (one heavy process at a time). Own code; data: Kleddamag v1.1.0 (MIT).
W=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S8/s8-kleddamag
cd $W
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2 NUMBA_NUM_THREADS=2 VECLIB_MAXIMUM_THREADS=2 NUMBA_CACHE_DIR=$W/.numba_cache
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
echo "chain start $(date)" >> logs/chain.log
while pgrep -f "run_a.py --out out/pathA_full_T464002.jsonl" > /dev/null; do sleep 10; done
echo "pathA main done $(date)" >> logs/chain.log
/usr/bin/time -p $PY src/controls.py > logs/controls.log 2>&1
echo "controls done $(date)" >> logs/chain.log
/usr/bin/time -p $PY src/e1_control.py > logs/e1_control.log 2>&1
echo "e1 done $(date)" >> logs/chain.log
LIST=$($PY - <<'PYEOF'
import json, random
rows=[json.loads(l) for l in open('out/pathA_full_T464002.jsonl') if '"interval"' in l]
assert len(rows)==2048
rows.sort(key=lambda r:(r['min'],r['idx']))
small=[r['idx'] for r in rows[:16]]
rest=sorted(set(range(2048))-set(small))
random.seed(20260926)
pick=sorted(random.sample(rest,48))
print(','.join(str(i) for i in small+pick))
PYEOF
)
echo "pathB list $LIST" >> logs/chain.log
/usr/bin/time -p $PY src/pathb.py --only $LIST --out out/pathB_64.jsonl > logs/pathB_64.log 2>&1
echo "pathB done $(date)" >> logs/chain.log
for T in 4675530093604551/1000000000000000 4673530093604551/1000000000000000 93/20; do
  N=$(echo $T | tr '/' '_')
  /usr/bin/time -p $PY src/run_a.py --T $T --out out/tscan_$N.jsonl > logs/tscan_$N.log 2>&1
  echo "tscan $T done $(date)" >> logs/chain.log
done
/usr/bin/time -p $PY src/probe.py --T 4675530093604551/1000000000000000 --out out/probe_U.jsonl > logs/probe_U.log 2>&1
echo "probe done $(date)" >> logs/chain.log
for T in 233/50 467/100 929/200; do
  N=$(echo $T | tr '/' '_')
  /usr/bin/time -p $PY src/run_a.py --T $T --out out/tscan_$N.jsonl > logs/tscan_$N.log 2>&1
  echo "tscan $T done $(date)" >> logs/chain.log
done
echo "chain end $(date)" >> logs/chain.log
