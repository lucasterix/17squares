"""Re-evaluate the census endpoints below 4.70 that are not level-2 tight, adding every individual face-normal angle
to the direction set (the default set uses tilt-group means, which can miss the exact normal by ~1e-3 deg and then the
tolerance 1e-7 rejects the tight links). FLOAT. Writes runs/odd_fix.json."""
import sys, json, math
import numpy as np
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b2-chain-census/src'); sys.path.insert(0, '.')
from cclib import normalize
import turnbudget as TB
out = []
for f in ('../runs/chainbreak_w0.jsonl', '../runs/local_w0.jsonl'):
    for l in open(f):
        r = json.loads(l)
        if not (r.get('maxover', 1) < 1e-11 and r['L'] < 4.70 and 'c3' in r and not (r.get('c3p2') is not None and r['c3p2'] <= 1e-6)):
            continue
        P, L, w, h = normalize(np.array(r['P'], float))
        ex = sorted({round(math.degrees(t) % 90.0, 9) for t in P[:, 2] if min(math.degrees(t) % 90.0, 90 - math.degrees(t) % 90.0) > 0.05})
        ex = ex + [x + 90.0 for x in ex]
        rec = dict(src=f[8:], seed=r['seed'], L=L, old_k2=r['c3p2'])
        for k in (0, 1, 2):
            q = TB.budget_chain(P, L, k, extra_deg=tuple(ex))
            rec['k%d' % k] = q['slack']; rec['k%d_nsq' % k] = len(q['squares'])
        out.append(rec)
        print('%.7f %-5s old k2 %.1e -> k0 %.1e k1 %.1e (nsq %d) k2 %.1e (nsq %d)' % (L, r['seed'], r['c3p2'], rec['k0'], rec['k1'], rec['k1_nsq'], rec['k2'], rec['k2_nsq']))
json.dump(out, open('../runs/odd_fix.json', 'w'), indent=1)
