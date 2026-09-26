"""Completeness check (FLOAT): polish a random sample of C's path records with Lsq <= U+0.01 that the loose labelling of
barriers2.py could not assign to a catalogued level ('other'), with strand C's own polish (own copy c_polish.py:
polish_robust + descent_filter K=4), and report the levels they land on.  New levels below U+0.0205 are listed.
A polished feasible configuration below U - 1e-9 would trigger the ALERT rule."""
import sys, json, glob, math, time
import numpy as np
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4a-atlas-m2/code')
from c_polish import descent_filter
from c_core import sep_min
exec(open('/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4a-atlas-m2/code/barriers2.py').read().split('truth = {}')[0])
ALERT = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/ALERT_CANDIDATE_BELOW_U.md'
NS = int(sys.argv[1]) if len(sys.argv) > 1 else 40
rng = np.random.default_rng(5)
pool = []
for f in sorted(glob.glob(WS + '/phase1/C/runs/camp17*_path.jsonl')):
    for line in open(f):
        d = json.loads(line)
        if d['Lsq'] <= U + 0.01 and label(d['Lsq'], tilt_list(d['X'])) == 'other':
            pool.append(d)
print('pool of unlabelled tier-1 records:', len(pool), flush=True)
idx = rng.choice(len(pool), size=min(NS, len(pool)), replace=False)
res = []
cat_levels = np.array(sorted(float(k) for k in levels))
for i in idx:
    d = pool[i]
    X = np.array(d['X'])
    out, nimp, stable = descent_filter(X, n, np.random.default_rng(d['seed'] + 7), K=4)
    Lp = float(out['L']); mo = float(out['maxover'])
    near = float(cat_levels[np.argmin(np.abs(cat_levels - Lp))])
    rec = dict(seed=d['seed'], Lsq=d['Lsq'], L_polished=Lp, maxover=mo, nearest_catalogued=near, dist=abs(Lp - near), stable=bool(stable))
    res.append(rec)
    if mo < 1e-11 and Lp < U - 1e-9:
        open(ALERT, 'a').write('# ALERT candidate below U from g4a-atlas-m2 polish_other\nL=%r\nX=%r\n' % (Lp, np.asarray(out['X']).tolist()))
        print('!!! ALERT', Lp, flush=True)
    print('Lsq %.6f -> polished %.9f (maxover %.1e) nearest catalogued %.6f (dist %.1e)' % (d['Lsq'], Lp, mo, near, abs(Lp - near)), flush=True)
json.dump(dict(pool=len(pool), sample=res), open(ME + '/runs/polish_other.json', 'w'), indent=1)
new = sorted(set(round(r['L_polished'], 6) for r in res if r['dist'] > 2e-6 and r['maxover'] < 1e-11))
print('polished levels not in the catalogue (dist > 2e-6):', new)
