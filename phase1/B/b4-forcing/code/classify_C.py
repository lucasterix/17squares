"""Classify strand C's E1-blind catalogue (phase1/C/catalogue.jsonl, read-only) below 4.70 with the level-k grammar
(turnbudget.py) and B2's straight chain (FLOAT). Writes runs/classify_C.json."""
import sys, os, json, collections
import numpy as np
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b2-chain-census/src')
sys.path.insert(0, HERE)
from cclib import normalize, best_straight_chain
import turnbudget as TB
rows = []
for l in open('/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/C/catalogue.jsonl'):
    try:
        rows.append(json.loads(l))
    except Exception:
        pass
out = []
seen = collections.Counter()
for r in sorted(rows, key=lambda r: r['L']):
    if r['L'] >= 4.70:
        continue
    key = round(r['L'], 6)
    seen[key] += 1
    if seen[key] > 3:
        continue
    X = np.array(r['X'], float); n = len(X) // 3
    P = np.stack([X[:n], X[n:2 * n], X[2 * n:]], 1)
    P, L, w, h = normalize(P)
    rec = dict(L=L, mode=r.get('mode'), worker=r.get('worker'))
    for k in (0, 1, 2):
        q = TB.budget_chain(P, L, k)
        rec['k%d' % k] = q['slack']; rec['k%d_nsq' % k] = len(q['squares'])
    rec['straight'] = L - best_straight_chain(P, L, step_deg=0.05)['bound']
    out.append(rec)
json.dump(out, open(os.path.join(HERE, '..', 'runs', 'classify_C.json'), 'w'), indent=1)
for o in out:
    print('%.7f straight %.1e k0 %.1e k1 %.1e (nsq %d) k2 %.1e  %s' % (o['L'], o['straight'], o['k0'], o['k1'], o['k1_nsq'], o['k2'], o['mode']))
