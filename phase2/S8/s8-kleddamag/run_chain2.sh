#!/bin/bash
# Follow-up: path B on 96 more intervals after chain 1 ends (only if started before 17:45). Own code; data Kleddamag v1.1.0 (MIT).
W=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S8/s8-kleddamag
cd $W
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2 NUMBA_NUM_THREADS=2 VECLIB_MAXIMUM_THREADS=2 NUMBA_CACHE_DIR=$W/.numba_cache
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
until grep -q "chain end" logs/chain.log; do sleep 10; done
NOW=$(date +%H%M)
if [ "$NOW" -ge 1745 ]; then echo "chain2 skipped at $(date)" >> logs/chain.log; exit 0; fi
LIST=$($PY - <<'PYEOF'
import json, random
rows=[json.loads(l) for l in open('out/pathA_full_T464002.jsonl') if '"interval"' in l]
done=set(json.loads(l)['idx'] for l in open('out/pathB_64.jsonl') if '"interval"' in l)
rows.sort(key=lambda r:(r['min'],r['idx']))
nxt=[r['idx'] for r in rows if r['idx'] not in done][:16]
rest=sorted(set(range(2048))-done-set(nxt))
random.seed(26092026)
print(','.join(str(i) for i in nxt+sorted(random.sample(rest,80))))
PYEOF
)
echo "chain2 start $(date) list $LIST" >> logs/chain.log
/usr/bin/time -p $PY src/pathb.py --only $LIST --out out/pathB_extra96.jsonl > logs/pathB_extra96.log 2>&1
echo "chain2 end $(date)" >> logs/chain.log
