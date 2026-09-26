"""Re-evaluate every census endpoint below 4.70 that is not level-1 tight with the default direction set, now with every
exact face-normal angle added (FLOAT). Endpoints already tight stay tight (more directions only raise the bound).
Writes runs/census_exactdirs.json."""
import sys, json, math, glob
import numpy as np
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b2-chain-census/src'); sys.path.insert(0, '.')
from cclib import normalize
import turnbudget as TB
out = []
for f in sorted(glob.glob('../runs/local_w*.jsonl')) + sorted(glob.glob('../runs/chainbreak_w*.jsonl')):
    for l in open(f):
        r = json.loads(l)
        if not (r.get('maxover', 1) < 1e-11 and r['L'] < 4.70 and 'c3' in r):
            continue
        if r.get('c3p1') is not None and r['c3p1'] <= 1e-6:
            continue
        P, L, w, h = normalize(np.array(r['P'], float))
        ex = sorted({round(math.degrees(t) % 90.0, 9) for t in P[:, 2] if min(math.degrees(t) % 90.0, 90 - math.degrees(t) % 90.0) > 0.05})
        ex = tuple(ex + [x + 90.0 for x in ex])
        rec = dict(src=f.split('/')[-1], seed=r['seed'], L=L, old_k1=r.get('c3p1'), old_k2=r.get('c3p2'))
        for k in (0, 1, 2):
            q = TB.budget_chain(P, L, k, extra_deg=ex)
            rec['k%d' % k] = q['slack']; rec['k%d_nsq' % k] = len(q['squares'])
        out.append(rec)
json.dump(out, open('../runs/census_exactdirs.json', 'w'), indent=1)
import collections
print('re-evaluated', len(out))
print('still not level-1 tight:', collections.Counter((round(o['L'], 6), o['src'][:5]) for o in out if o['k1'] > 1e-6))
print('not level-2 tight:', [(round(o['L'], 6), o['seed'], '%.1e' % o['k2']) for o in out if o['k2'] > 1e-6])
print('max k2 nsq', max(o['k2_nsq'] for o in out) if out else None)
