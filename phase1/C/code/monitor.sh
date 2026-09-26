#!/bin/bash
# monitor the c1-blind-search campaign (read-only)
C=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/C
cat $C/STATUS.md
echo; echo "== live workers =="; ps aux | grep "C/code/worker.py" | grep -v grep | awk '{print $2, "cpu%="$3, "time="$10, $15, $16, $17}'
echo; echo "== ALERT =="; if [ -f /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/ALERT_CANDIDATE_BELOW_U.md ]; then echo "ALERT FILE PRESENT"; head -20 /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/ALERT_CANDIDATE_BELOW_U.md; else echo "none"; fi
[ -f $C/STOP ] && echo "STOP file present: $(cat $C/STOP)"
echo; echo "== campaign n=17 per engine/mode (E1 hits / chains) =="
/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python - << 'PY'
import json, glob, collections
C = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/C'
tot = collections.Counter(); hit = collections.Counter(); cpu = collections.Counter(); low = collections.Counter()
for f in glob.glob(C + '/runs/camp17*_w*.jsonl'):
    if f.endswith('_path.jsonl'):
        continue
    for line in open(f):
        try:
            r = json.loads(line)
        except Exception:
            continue
        k = (f.split('/')[-1].split('_w')[0], r.get('engine', '?'), r.get('mode', '?'))
        tot[k] += 1; cpu[k] += r.get('cpu', 0)
        if r.get('hit'): hit[k] += 1
        L = r.get('Lpol', r.get('Lsq', 9))
        low[round(L, 6)] += 1
for k in sorted(tot):
    print('%-8s %-4s %-8s chains %6d  E1 hits %5d  p=%.3f  CPU/hit %.0f s' % (k[0], k[1], k[2], tot[k], hit[k], hit[k] / tot[k], cpu[k] / max(hit[k], 1)))
T = sum(tot.values()); H = sum(hit.values()); CP = sum(cpu.values())
if T:
    print('ALL chains %d  E1 hits %d  p=%.4f  CPU/hit %.0f s' % (T, H, H / T, CP / max(H, 1)))
    print('lowest endpoint values:', sorted(low.items())[:12])
PY
